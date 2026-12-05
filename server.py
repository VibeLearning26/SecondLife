"""SecondLife shared campus exchange demo. Python standard library only.

Run:  py -3 server.py --lan
Then open the printed Wi-Fi address on both laptops.
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import queue
import re
import secrets
import socket
import sqlite3
import threading
import time
import unicodedata
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SCHEMA = 2
SESSION_HOURS = 12
CATEGORIES = ("Books", "Electronics", "Stationery", "Clothing", "Other")
CONDITIONS = ("Like New", "Good", "Fair")
MODES = ("free", "sale", "rent")
FILES = {
    "index.html": "text/html",
    "style.css": "text/css",
    "js/api.js": "text/javascript",
    "js/matching.js": "text/javascript",
    "js/app.js": "text/javascript",
}
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'"
    ),
}

USERS = (
    dict(id="taylor", name="Taylor Bennett", initials="TB", color="#2f6b49",
         program="Design & Media", focus="Seller demo",
         blurb="Books, gadgets, and a very tidy shelf."),
    dict(id="maya", name="Maya Chen", initials="MC", color="#a45c3d",
         program="Engineering", focus="Seller demo",
         blurb="Lends the useful things, keeps the memories."),
    dict(id="jordan", name="Jordan Ellis", initials="JE", color="#3d6480",
         program="Business", focus="Receiver demo",
         blurb="Looking for a calculator and a good desk lamp."),
    dict(id="sam", name="Sam Rivera", initials="SR", color="#7a5a8f",
         program="Life Sciences", focus="Receiver demo",
         blurb="Hunting for textbooks and rainy-day layers."),
)
USER_BY_ID = {u["id"]: u for u in USERS}

STOP = set("a an the and or of for in to with i my me need needs looking please any some at would like".split())
ALIASES = {
    "textbook": "book", "textbooks": "book", "books": "book",
    "calculators": "calculator", "calc": "calculator", "graphing": "calculator",
    "notebooks": "notebook", "pens": "pen", "pencils": "pencil",
    "stationary": "stationery", "maths": "math", "mathematics": "math",
}


# --------------------------------------------------------------------------- helpers

def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def ago(days: float = 0, hours: float = 0) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days, hours=hours)).isoformat()


def uid() -> str:
    return secrets.token_hex(12)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def money(paise: int) -> str:
    return "₹" + (str(paise // 100) if paise % 100 == 0 else f"{paise / 100:.2f}")


def words(text: str) -> set[str]:
    raw = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).lower())
    return {ALIASES.get(w, w) for w in raw if w not in STOP}


def score(need: dict, item: dict) -> int:
    if (need["status"] != "open" or item["status"] != "available"
            or item["ownerId"] == need["requestedBy"] or item["category"] != need["category"]):
        return 0
    keys = words(need["name"])
    if not keys:
        return 0
    coverage = len(keys & words(item["name"] + " " + item["description"])) / len(keys)
    return round(100 * coverage) if coverage >= 0.67 else 0


def terms(item: dict) -> str:
    if item["mode"] == "free":
        return "Free to collect"
    if item["mode"] == "sale":
        return money(item["price"]) + " to buy"
    extra = f" + {money(item['deposit'])} deposit" if item.get("deposit") else ""
    return f"{money(item['price'])}/day{extra}"


class Problem(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def require(test, message: str, status: int = 400):
    if not test:
        raise Problem(message, status)


def field(payload: dict, key: str, limit: int, minimum: int = 1) -> str:
    value = payload.get(key)
    require(isinstance(value, str) and minimum <= len(value.strip()) <= limit,
            f"Check the {key} field.", 422)
    return value.strip()


def optional(payload: dict, key: str, limit: int) -> str:
    value = payload.get(key)
    if value is None:
        return ""
    require(isinstance(value, str) and len(value.strip()) <= limit,
            f"Check the {key} field.", 422)
    return value.strip()


def price_value(payload: dict, key: str, required: bool = True, allow_zero: bool = False) -> int:
    raw = payload.get(key)
    if raw in (None, "") and not required:
        return 0
    require(isinstance(raw, (str, int, float)) and not isinstance(raw, bool), "Enter a valid amount.", 422)
    text = str(raw).strip()
    require(re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,2})?", text), "Enter an amount with up to two decimal places.", 422)
    try:
        value = int(Decimal(text) * 100)
    except (InvalidOperation, ValueError):
        raise Problem("Enter a valid amount.", 422)
    require(value > 0 or allow_zero, "Enter a positive amount.", 422)
    return value


def duration(payload: dict) -> int:
    days = payload.get("days", 1)
    require(type(days) is int and 1 <= days <= 30, "Choose a rental duration from 1 to 30 days.", 422)
    return days


def find(rows: list, key: str, value):
    return next((row for row in rows if row.get(key) == value), None)


def active_for(state: dict, key: str, value) -> dict | None:
    return next((t for t in state["transactions"]
                 if t["status"] in ("reserved", "on loan") and t.get(key) == value), None)


def actor(state: dict, user_id: str) -> str:
    return USER_BY_ID[user_id]["name"]


# --------------------------------------------------------------------------- seed

def seed() -> dict:
    items = []

    def item(owner, name, category, condition, description, location, mode,
             price=0, deposit=0, status="available", days=0):
        row = dict(id=uid(), ownerId=owner, name=name, category=category,
                   condition=condition, description=description, location=location,
                   mode=mode, price=price, deposit=deposit, status=status,
                   createdAt=ago(days=days, hours=3))
        items.append(row)
        return row

    calculator = item("taylor", "Scientific calculator", "Electronics", "Like New",
                      "Two-line display, slide cover, and fresh batteries. Perfect for stats.",
                      "Library entrance", "rent", 4000, 20000, days=3)
    item("taylor", "Field notes sketchbook", "Stationery", "Good",
         "Unlined A5, 64 pages. A few pencil marks on the first page.",
         "Design studio", "free", days=2)
    item("maya", "Introduction to Botany", "Books", "Good",
         "Illustrated first-year guide. Light notes in chapter two.",
         "Science block", "sale", 45000, days=4)
    item("maya", "Warm desk lamp", "Electronics", "Good",
         "Warm LED light with an adjustable arm. Works perfectly.",
         "Hostel C lobby", "sale", 70000, days=5)
    item("taylor", "Charcoal winter jacket", "Clothing", "Like New",
         "Size M, warm and clean. Looking for a new rainy-day owner.",
         "Student union", "free", days=6)
    item("maya", "Yoga mat with strap", "Other", "Like New",
         "Six millimetres of cushioning and a carry strap.",
         "Sports centre", "rent", 2500, 10000, days=7)
    tripod = item("taylor", "Pocket mini tripod", "Electronics", "Good",
                  "Folds to pocket size and holds a phone securely.",
                  "Library entrance", "sale", 30000, status="reused", days=9)

    need = dict(id=uid(), requestedBy="jordan", name="Scientific calculator",
                category="Electronics", note="Happy to rent it for a week.",
                status="open", createdAt=ago(hours=2))

    transactions = [dict(
        id=uid(), itemId=tripod["id"], needId=None, offerId=None,
        donorId="taylor", receiverId="sam", status="completed", mode="sale",
        rate=30000, deposit=0, days=1, total=30000, grandTotal=30000,
        createdAt=ago(days=8), completedAt=ago(days=6), dueAt=None, returnedAt=None,
    )]

    alerts = []
    for user_id in ("taylor", "maya", "sam"):
        best = None
        for candidate in items:
            if candidate["ownerId"] == user_id and score(need, candidate):
                best = candidate
                break
        if best:
            message = (f"Jordan Ellis needs a {need['name']}. Your {best['name']} "
                       f"is a {score(need, best)}% match — send an offer.")
        else:
            message = f"Jordan Ellis is looking for a {need['name']} in {need['category']}."
        alerts.append(dict(id=uid(), user=user_id, kind="need",
                           title="New campus request", message=message,
                           view="sell-view", needId=need["id"], read=False,
                           createdAt=ago(hours=2)))

    return dict(schema=SCHEMA, items=items, needs=[need], offers=[],
                transactions=transactions, alerts=alerts, revision=1)


# --------------------------------------------------------------------------- notifications

def notify(state: dict, user: str, kind: str, title: str, message: str, view: str, **refs):
    if user not in USER_BY_ID:
        return
    alert = dict(id=uid(), user=user, kind=kind, title=title, message=message,
                 view=view, read=False, createdAt=stamp())
    alert.update({k: v for k, v in refs.items() if v})
    state["alerts"].insert(0, alert)
    owned = [a for a in state["alerts"] if a["user"] == user]
    if len(owned) > 120:
        drop = {a["id"] for a in sorted(owned, key=lambda a: a["createdAt"], reverse=True)[120:]}
        state["alerts"] = [a for a in state["alerts"] if a["id"] not in drop]


def notify_matches(state: dict, item: dict, skip_need: str | None = None):
    for need in state["needs"]:
        if need["id"] == skip_need:
            continue
        match = score(need, item)
        if match:
            notify(state, need["requestedBy"], "match", "A new match for your request",
                   f"{actor(state, item['ownerId'])} listed {item['name']} — {terms(item)} "
                   f"at {item['location']}. It is a {match}% match for “{need['name']}”.",
                   "requests-view", itemId=item["id"], needId=need["id"])


def notify_need(state: dict, need: dict):
    for user in USERS:
        if user["id"] == need["requestedBy"]:
            continue
        best = None
        for item in state["items"]:
            if item["ownerId"] == user["id"] and score(need, item):
                best = item
                break
        if best:
            message = (f"{actor(state, need['requestedBy'])} needs a {need['name']}. "
                       f"Your {best['name']} is a {score(need, best)}% match — send an offer.")
        else:
            message = (f"{actor(state, need['requestedBy'])} is looking for a {need['name']} "
                       f"in {need['category']}.")
        notify(state, user["id"], "need", "New campus request", message,
               "sell-view", needId=need["id"])


def close_offers(state: dict, *, item_id=None, need_id=None, keep_id=None, reason="closed"):
    for offer in state["offers"]:
        if offer["status"] != "pending" or offer["id"] == keep_id:
            continue
        if (item_id and offer["itemId"] == item_id) or (need_id and offer["needId"] == need_id):
            offer["status"] = "declined"
            offer["respondedAt"] = stamp()
            notify(state, offer["fromId"], "offer_closed", "Offer closed",
                   f"Your offer for {offer['name']} was closed: {reason}.",
                   "sell-view", offerId=offer["id"], needId=offer["needId"], itemId=offer["itemId"])


# --------------------------------------------------------------------------- actions

def make_transaction(state: dict, item: dict, receiver: str, *,
                     need: dict | None, offer: dict | None, days: int) -> dict:
    rate = item["price"]
    deposit = item.get("deposit", 0) if item["mode"] == "rent" else 0
    total = rate * days if item["mode"] == "rent" else rate
    transaction = dict(
        id=uid(), itemId=item["id"], needId=need["id"] if need else None,
        offerId=offer["id"] if offer else None, donorId=item["ownerId"],
        receiverId=receiver, status="reserved", mode=item["mode"], rate=rate,
        deposit=deposit, days=days, total=total, grandTotal=total + deposit,
        createdAt=stamp(), completedAt=None, dueAt=None, returnedAt=None,
    )
    state["transactions"].insert(0, transaction)
    item["status"] = "reserved"
    if need:
        need["status"] = "reserved"
        close_offers(state, need_id=need["id"], keep_id=offer["id"] if offer else None,
                     reason="another offer was accepted")
    return transaction


def apply(state: dict, user: str, action: str, p: dict):
    if action == "listing.create":
        category = field(p, "category", 30)
        condition = field(p, "condition", 20)
        mode = field(p, "mode", 10)
        require(category in CATEGORIES, "Choose a valid category.", 422)
        require(condition in CONDITIONS, "Choose a valid condition.", 422)
        require(mode in MODES, "Choose free, sale, or rent.", 422)
        price = 0 if mode == "free" else price_value(p, "price")
        deposit = 0
        if mode == "rent":
            deposit = price_value(p, "deposit", required=False, allow_zero=True)
        item = dict(id=uid(), ownerId=user, name=field(p, "name", 80),
                    category=category, condition=condition,
                    description=field(p, "description", 400),
                    location=field(p, "location", 80), mode=mode, price=price,
                    deposit=deposit, status="available", createdAt=stamp())
        state["items"].insert(0, item)
        offer = None
        target_id = p.get("targetNeedId")
        if target_id:
            need = find(state["needs"], "id", target_id)
            require(need and need["status"] == "open", "That request is no longer open.", 409)
            require(need["requestedBy"] != user, "This is your own request.", 409)
            require(need["category"] == category, "Match the request category first.", 422)
            offer = dict(id=uid(), needId=need["id"], itemId=item["id"],
                         fromId=user, toId=need["requestedBy"],
                         message=optional(p, "offerMessage", 240),
                         name=item["name"], category=category, condition=condition,
                         mode=mode, price=price, deposit=deposit,
                         location=item["location"], status="pending",
                         createdAt=stamp(), respondedAt=None)
            state["offers"].insert(0, offer)
            notify(state, need["requestedBy"], "offer", f"New offer from {actor(state, user)}",
                   f"{actor(state, user)} offered {item['name']} — {terms(item)} at "
                   f"{item['location']} for your request “{need['name']}”."
                   + (f" Note: {offer['message']}" if offer["message"] else ""),
                   "requests-view", offerId=offer["id"], needId=need["id"], itemId=item["id"])
        notify_matches(state, item, skip_need=target_id)

    elif action == "need.create":
        category = field(p, "category", 30)
        require(category in CATEGORIES, "Choose a valid category.", 422)
        need = dict(id=uid(), requestedBy=user, name=field(p, "name", 80),
                    category=category, note=optional(p, "note", 240),
                    status="open", createdAt=stamp())
        state["needs"].insert(0, need)
        notify_need(state, need)

    elif action == "need.cancel":
        need = find(state["needs"], "id", p.get("needId"))
        require(need and need["requestedBy"] == user, "Unknown request.", 404)
        require(need["status"] == "open", "This request can no longer be cancelled.", 409)
        need["status"] = "cancelled"
        close_offers(state, need_id=need["id"], reason="the request was withdrawn")

    elif action == "offer.create":
        need = find(state["needs"], "id", p.get("needId"))
        item = find(state["items"], "id", p.get("itemId"))
        require(need and item, "Choose a request and one of your listings.", 404)
        require(need["status"] == "open", "This request is no longer open.", 409)
        require(item["ownerId"] == user, "You can only offer your own listing.", 403)
        require(item["status"] == "available", "That listing is no longer available.", 409)
        require(need["requestedBy"] != user, "You cannot offer to your own request.", 409)
        require(need["category"] == item["category"], "The item and request categories must match.", 422)
        require(not any(o["status"] == "pending" and o["needId"] == need["id"]
                        and o["itemId"] == item["id"] for o in state["offers"]),
                "You already sent this offer.", 409)
        offer = dict(id=uid(), needId=need["id"], itemId=item["id"],
                     fromId=user, toId=need["requestedBy"],
                     message=optional(p, "message", 240), name=item["name"],
                     category=item["category"], condition=item["condition"],
                     mode=item["mode"], price=item["price"],
                     deposit=item.get("deposit", 0), location=item["location"],
                     status="pending", createdAt=stamp(), respondedAt=None)
        state["offers"].insert(0, offer)
        notify(state, need["requestedBy"], "offer", f"New offer from {actor(state, user)}",
               f"{actor(state, user)} offered {item['name']} — {terms(item)} at "
               f"{item['location']} for your request “{need['name']}”."
               + (f" Note: {offer['message']}" if offer["message"] else ""),
               "requests-view", offerId=offer["id"], needId=need["id"], itemId=item["id"])

    elif action == "offer.withdraw":
        offer = find(state["offers"], "id", p.get("offerId"))
        require(offer and offer["fromId"] == user, "Unknown offer.", 404)
        require(offer["status"] == "pending", "This offer is already closed.", 409)
        offer["status"] = "withdrawn"
        offer["respondedAt"] = stamp()
        notify(state, offer["toId"], "offer_closed", "Offer withdrawn",
               f"{actor(state, user)} withdrew the offer for {offer['name']}.",
               "requests-view", offerId=offer["id"])

    elif action == "offer.decline":
        offer = find(state["offers"], "id", p.get("offerId"))
        require(offer and offer["toId"] == user, "Unknown offer.", 404)
        require(offer["status"] == "pending", "This offer is already closed.", 409)
        offer["status"] = "declined"
        offer["respondedAt"] = stamp()
        notify(state, offer["fromId"], "offer_closed", "Offer declined",
               f"{actor(state, user)} declined your offer for {offer['name']}.",
               "sell-view", offerId=offer["id"], needId=offer["needId"], itemId=offer["itemId"])

    elif action == "offer.accept":
        offer = find(state["offers"], "id", p.get("offerId"))
        require(offer and offer["toId"] == user, "Unknown offer.", 404)
        require(offer["status"] == "pending", "This offer is already closed.", 409)
        need = find(state["needs"], "id", offer["needId"])
        item = find(state["items"], "id", offer["itemId"])
        require(need and need["status"] == "open", "This request is no longer open.", 409)
        require(item and item["status"] == "available", "This listing is no longer available.", 409)
        require(not active_for(state, "needId", need["id"]), "This request already has a reservation.", 409)
        require(not active_for(state, "itemId", item["id"]), "This listing already has a reservation.", 409)
        days = duration(p) if item["mode"] == "rent" else 1
        transaction = make_transaction(state, item, user, need=need, offer=offer, days=days)
        offer["status"] = "accepted"
        offer["respondedAt"] = stamp()
        notify(state, offer["fromId"], "accepted", "Offer accepted",
               f"{actor(state, user)} accepted your offer for {item['name']}. "
               f"Confirm the handover when you meet.",
               "sell-view", offerId=offer["id"], needId=need["id"],
               itemId=item["id"], transactionId=transaction["id"])

    elif action == "reserve":
        item = find(state["items"], "id", p.get("itemId"))
        require(item and item["status"] == "available", "This listing is no longer available.", 409)
        require(item["ownerId"] != user, "This is your own listing.", 409)
        require(not active_for(state, "itemId", item["id"]), "This listing already has a reservation.", 409)
        need = None
        if p.get("needId"):
            need = find(state["needs"], "id", p["needId"])
            require(need and need["requestedBy"] == user, "Unknown request.", 404)
            require(need["status"] == "open", "This request is no longer open.", 409)
            require(not active_for(state, "needId", need["id"]), "This request already has a reservation.", 409)
            require(score(need, item) > 0, "This listing no longer matches the request.", 409)
        days = duration(p) if item["mode"] == "rent" else 1
        transaction = make_transaction(state, item, user, need=need, offer=None, days=days)
        close_offers(state, item_id=item["id"], need_id=need["id"] if need else None,
                     reason="someone else reserved the item")
        notify(state, item["ownerId"], "reserved", "New reservation",
               f"{actor(state, user)} reserved {item['name']}. Arrange the campus pickup.",
               "sell-view", itemId=item["id"], transactionId=transaction["id"],
               needId=need["id"] if need else None)

    elif action == "cancel":
        transaction = find(state["transactions"], "id", p.get("transactionId"))
        require(transaction and user in (transaction["donorId"], transaction["receiverId"]),
                "Unknown reservation.", 404)
        require(transaction["status"] == "reserved", "This reservation is already closed.", 409)
        item = find(state["items"], "id", transaction["itemId"])
        transaction["status"] = "cancelled"
        if item:
            item["status"] = "available"
        if transaction["needId"]:
            need = find(state["needs"], "id", transaction["needId"])
            if need and need["status"] == "reserved":
                need["status"] = "open"
        if transaction["offerId"]:
            offer = find(state["offers"], "id", transaction["offerId"])
            if offer and offer["status"] == "accepted":
                offer["status"] = "cancelled"
        other = transaction["receiverId"] if user == transaction["donorId"] else transaction["donorId"]
        notify(state, other, "cancelled", "Reservation cancelled",
               f"{actor(state, user)} cancelled the reservation for "
               f"{item['name'] if item else 'an item'}. It is available again.",
               "activity-view", itemId=transaction["itemId"],
               transactionId=transaction["id"], needId=transaction["needId"])

    elif action == "complete":
        transaction = find(state["transactions"], "id", p.get("transactionId"))
        require(transaction, "Unknown reservation.", 404)
        require(user == transaction["donorId"], "Only the owner can confirm the handover.", 403)
        require(transaction["status"] == "reserved", "This reservation is already closed.", 409)
        item = find(state["items"], "id", transaction["itemId"])
        require(item, "The listing could not be found.", 404)
        transaction["completedAt"] = stamp()
        if transaction["mode"] == "rent":
            transaction["status"] = "on loan"
            item["status"] = "on loan"
            transaction["dueAt"] = (
                datetime.now(timezone.utc) + timedelta(days=transaction["days"])
            ).isoformat()
        else:
            transaction["status"] = "completed"
            item["status"] = "reused"
        if transaction["needId"]:
            need = find(state["needs"], "id", transaction["needId"])
            if need:
                need["status"] = "fulfilled"
        extra = ""
        if transaction["mode"] == "rent":
            extra = f" Return it by {transaction['dueAt'][:10]}."
        notify(state, transaction["receiverId"], "completed", "Handover confirmed",
               f"{actor(state, user)} confirmed the handover for {item['name']}.{extra}",
               "activity-view", itemId=item["id"], transactionId=transaction["id"],
               needId=transaction["needId"])

    elif action == "return":
        transaction = find(state["transactions"], "id", p.get("transactionId"))
        require(transaction, "Unknown rental.", 404)
        require(user == transaction["donorId"], "Only the owner can confirm a return.", 403)
        require(transaction["status"] == "on loan", "This rental is already closed.", 409)
        item = find(state["items"], "id", transaction["itemId"])
        transaction["status"] = "returned"
        transaction["returnedAt"] = stamp()
        if item:
            item["status"] = "available"
        notify(state, transaction["receiverId"], "returned", "Rental returned",
               f"{actor(state, user)} marked {item['name'] if item else 'the rental'} returned. "
               f"Thanks for closing the loop.",
               "activity-view", itemId=transaction["itemId"], transactionId=transaction["id"])

    elif action == "listing.remove":
        item = find(state["items"], "id", p.get("itemId"))
        require(item and item["ownerId"] == user, "Unknown listing.", 404)
        require(item["status"] == "available", "Only an available listing can be removed.", 409)
        require(not active_for(state, "itemId", item["id"]), "Cancel the reservation first.", 409)
        close_offers(state, item_id=item["id"], reason="the listing was removed")
        item["status"] = "removed"

    elif action == "alert.read":
        alert = find(state["alerts"], "id", p.get("alertId"))
        require(alert and alert["user"] == user, "Unknown notification.", 404)
        alert["read"] = True

    elif action == "alert.read_all":
        for alert in state["alerts"]:
            if alert["user"] == user:
                alert["read"] = True

    else:
        raise Problem("Unknown action.", 404)

    state["revision"] += 1


# --------------------------------------------------------------------------- state shaping

def public_user(user: dict) -> dict:
    return dict(user)


def state_for(state: dict, user: str | None) -> dict:
    items = [i for i in state["items"] if i["status"] != "removed"]
    needs = []
    offers = []
    transactions = []
    alerts = []
    matches = {}
    offers_pending = 0
    if user:
        open_offers = [o for o in state["offers"] if o["status"] == "pending"]
        counts = {}
        for offer in open_offers:
            counts[offer["needId"]] = counts.get(offer["needId"], 0) + 1
        needs = [dict(n, offerCount=counts.get(n["id"], 0)) for n in state["needs"]]
        offers = [o for o in state["offers"] if user in (o["fromId"], o["toId"])]
        transactions = [t for t in state["transactions"]
                        if user in (t["donorId"], t["receiverId"])]
        alerts = [a for a in state["alerts"] if a["user"] == user]
        offers_pending = sum(1 for o in offers if o["status"] == "pending" and o["toId"] == user)
        for need in needs:
            if need["requestedBy"] != user or need["status"] != "open":
                continue
            if active_for(state, "needId", need["id"]):
                continue
            ranked = []
            for item in items:
                value = score(need, item)
                if value:
                    ranked.append(dict(itemId=item["id"], score=value))
            matches[need["id"]] = sorted(ranked, key=lambda m: -m["score"])

    impacted = []
    for transaction in state["transactions"]:
        if not transaction.get("completedAt"):
            continue
        item = find(state["items"], "id", transaction["itemId"])
        if not item:
            continue
        impacted.append(dict(
            id=transaction["id"], itemId=item["id"], itemName=item["name"],
            category=item["category"], donorId=transaction["donorId"],
            donorName=USER_BY_ID.get(transaction["donorId"], {}).get("name", "A student"),
            receiverId=transaction["receiverId"],
            receiverName=USER_BY_ID.get(transaction["receiverId"], {}).get("name", "A student"),
            mode=transaction["mode"], total=transaction.get("grandTotal", 0),
            listedAt=item["createdAt"], reservedAt=transaction["createdAt"],
            completedAt=transaction["completedAt"],
        ))
    impacted.sort(key=lambda x: x["completedAt"], reverse=True)

    return dict(
        schema=SCHEMA,
        revision=state["revision"],
        serverTime=stamp(),
        currentUserId=user,
        currentUser=public_user(USER_BY_ID[user]) if user else None,
        users=[public_user(u) for u in USERS],
        items=items,
        needs=needs,
        offers=offers,
        transactions=transactions,
        alerts=alerts,
        matches=matches,
        impact=impacted,
        stats=dict(
            items=len(items),
            available=sum(1 for i in items if i["status"] == "available"),
            openNeeds=sum(1 for n in state["needs"] if n["status"] == "open"),
            handovers=len(impacted),
            offersPending=offers_pending,
        ),
        unread=sum(1 for a in alerts if not a["read"]),
    )


# --------------------------------------------------------------------------- storage + live events

class Broadcaster:
    def __init__(self):
        self._subs: set[queue.Queue] = set()
        self._lock = threading.Lock()

    def subscribe(self) -> queue.Queue:
        channel: queue.Queue = queue.Queue(maxsize=16)
        with self._lock:
            self._subs.add(channel)
        return channel

    def unsubscribe(self, channel: queue.Queue):
        with self._lock:
            self._subs.discard(channel)

    def publish(self, revision: int):
        with self._lock:
            channels = list(self._subs)
        for channel in channels:
            try:
                channel.put_nowait(revision)
            except queue.Full:
                pass


class Exchange:
    def __init__(self, file: Path):
        self.file = file
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.events = Broadcaster()
        with closing(sqlite3.connect(self.file, timeout=10)) as db:
            db.executescript(
                "CREATE TABLE IF NOT EXISTS board(id INTEGER PRIMARY KEY, data TEXT NOT NULL);"
                "CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user TEXT NOT NULL, expires REAL NOT NULL);"
            )
            row = db.execute("SELECT data FROM board WHERE id=1").fetchone()
            fresh = seed()
            if row:
                try:
                    current = json.loads(row[0])
                except (ValueError, TypeError):
                    current = None
                if not isinstance(current, dict) or current.get("schema") != SCHEMA:
                    current = fresh
                    db.execute("UPDATE board SET data=? WHERE id=1",
                               (json.dumps(current, ensure_ascii=False),))
            else:
                current = fresh
                db.execute("INSERT INTO board VALUES(1,?)",
                           (json.dumps(current, ensure_ascii=False),))
            db.commit()

    def _read(self, db) -> dict:
        row = db.execute("SELECT data FROM board WHERE id=1").fetchone()
        require(row, "The demo board is missing.", 500)
        return json.loads(row[0])

    def state(self, user: str | None) -> dict:
        with closing(sqlite3.connect(self.file, timeout=10)) as db:
            return state_for(self._read(db), user)

    def user_for(self, token: str) -> str | None:
        if not token:
            return None
        with closing(sqlite3.connect(self.file, timeout=10)) as db:
            row = db.execute("SELECT user FROM sessions WHERE token=? AND expires>?",
                             (digest(token), time.time())).fetchone()
            return row[0] if row else None

    def login(self, user: str, old_token: str = "") -> str:
        token = secrets.token_urlsafe(32)
        now = time.time()
        with closing(sqlite3.connect(self.file, timeout=10)) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                if old_token:
                    db.execute("DELETE FROM sessions WHERE token=?", (digest(old_token),))
                db.execute("DELETE FROM sessions WHERE expires<=?", (now,))
                db.execute("INSERT INTO sessions VALUES(?,?,?)",
                           (digest(token), user, now + SESSION_HOURS * 3600))
                db.commit()
            except Exception:
                db.rollback()
                raise
        return token

    def logout(self, token: str):
        if not token:
            return
        with closing(sqlite3.connect(self.file, timeout=10)) as db:
            db.execute("DELETE FROM sessions WHERE token=?", (digest(token),))
            db.commit()

    def action(self, user: str, payload: dict) -> dict:
        action = payload.get("action")
        require(isinstance(action, str) and action, "Choose an action.", 422)
        with closing(sqlite3.connect(self.file, timeout=10)) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                state = self._read(db)
                apply(state, user, action, payload)
                db.execute("UPDATE board SET data=? WHERE id=1",
                           (json.dumps(state, ensure_ascii=False),))
                db.commit()
            except Exception:
                db.rollback()
                raise
        self.events.publish(state["revision"])
        return state_for(state, user)


# --------------------------------------------------------------------------- HTTP

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "SecondLife/2"

    def log_message(self, fmt, *args):
        pass

    def token(self) -> str:
        cookie = SimpleCookie()
        cookie.load(self.headers.get("Cookie", ""))
        return cookie["secondlife_session"].value if "secondlife_session" in cookie else ""

    def response(self, status: int, data, mime: str = "application/json",
                 cookie: str | None = None, extra: dict | None = None):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        for key, value in SECURITY_HEADERS.items():
            self.send_header(key, value)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def session_cookie(self, token: str) -> str:
        return (f"secondlife_session={token}; HttpOnly; SameSite=Strict; Path=/; "
                f"Max-Age={SESSION_HOURS * 3600}")

    def read_payload(self) -> dict:
        origin = self.headers.get("Origin")
        host = self.headers.get("Host")
        require(not origin or urlsplit(origin).netloc == host,
                "Cross-site request refused.", 403)
        require(self.headers.get_content_type() == "application/json",
                "JSON required.", 415)
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise Problem("Invalid request size.", 400)
        require(0 < length <= 32768, "Request too large.", 413)
        try:
            payload = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError):
            raise Problem("Invalid request.", 400)
        require(isinstance(payload, dict), "Invalid request.", 400)
        return payload

    def stream(self, exchange: Exchange):
        channel = exchange.events.subscribe()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "keep-alive")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            self.wfile.write(b"retry: 2500\n\n")
            self.wfile.flush()
            while True:
                try:
                    revision = channel.get(timeout=15)
                    data = json.dumps({"revision": revision}).encode()
                    self.wfile.write(b"event: refresh\ndata: " + data + b"\n\n")
                except queue.Empty:
                    self.wfile.write(b": keep-alive\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
            pass
        finally:
            exchange.events.unsubscribe(channel)
            self.close_connection = True

    def serve(self):
        path = urlsplit(self.path).path
        exchange: Exchange = self.server.exchange
        post = self.command == "POST"

        if not path.startswith("/api/"):
            require(not post, "Method not allowed.", 405)
            name = "index.html" if path in ("", "/") else path.lstrip("/")
            require(name in FILES, "File not found.", 404)
            body = (ROOT / name).read_bytes()
            return self.response(200, body, FILES[name])

        payload = self.read_payload() if post else {}

        if path == "/api/login":
            require(post, "Method not allowed.", 405)
            user = payload.get("userId")
            require(isinstance(user, str) and user in USER_BY_ID,
                    "Choose a demo account.", 422)
            token = exchange.login(user, self.token())
            return self.response(200, exchange.state(user), cookie=self.session_cookie(token))

        if path == "/api/logout":
            require(post, "Method not allowed.", 405)
            exchange.logout(self.token())
            return self.response(200, {"ok": True},
                                 cookie="secondlife_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0")

        user = exchange.user_for(self.token())

        if path == "/api/state":
            require(not post, "Method not allowed.", 405)
            return self.response(200, exchange.state(user))

        if path == "/api/events":
            require(not post, "Method not allowed.", 405)
            require(user, "Sign in again to continue.", 401)
            return self.stream(exchange)

        require(path == "/api/action", "Unknown endpoint.", 404)
        require(post, "Method not allowed.", 405)
        require(user, "Sign in again to continue.", 401)
        return self.response(200, exchange.action(user, payload))

    def do_GET(self):
        try:
            self.serve()
        except Problem as problem:
            self.response(problem.status, {"error": str(problem)})
        except (ValueError, TypeError, UnicodeError):
            self.response(400, {"error": "Invalid request."})

    do_POST = do_GET


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def lan_addresses() -> list[str]:
    found = set()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("8.8.8.8", 80))
            found.add(probe.getsockname()[0])
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            found.add(info[4][0])
    except OSError:
        pass
    private = []
    for address in found:
        try:
            parsed = ipaddress.ip_address(address)
        except ValueError:
            continue
        if parsed.is_private and not parsed.is_loopback:
            private.append(address)
    return sorted(set(private))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", default=None, help="Address to bind (default 127.0.0.1).")
    parser.add_argument("--lan", action="store_true",
                        help="Listen on all interfaces and print Wi-Fi addresses for the second laptop.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--data", type=Path,
                        default=Path.home() / ".secondlife" / "exchange.sqlite3")
    parser.add_argument("--reset", action="store_true", help="Start from a fresh demo board.")
    args = parser.parse_args()

    if args.reset and args.data.exists():
        args.data.unlink()
    bind = args.bind or ("0.0.0.0" if args.lan else "127.0.0.1")
    exchange = Exchange(args.data)
    httpd = Server((bind, args.port), Handler)
    httpd.exchange = exchange

    print("\nSecondLife is running.")
    print(f"  This laptop: http://127.0.0.1:{args.port}")
    if bind == "0.0.0.0":
        addresses = lan_addresses()
        for address in addresses:
            print(f"  Second laptop: http://{address}:{args.port}")
        if not addresses:
            print("  Second laptop: run ipconfig and use this laptop's Wi-Fi IPv4 address.")
        print("\n  Use the same URL on both laptops, on the same trusted Wi-Fi.")
        print("  The demo has no passwords. Use one account per laptop.")
    else:
        print("  For two laptops, restart with: py -3 server.py --lan")
    print("\n  Demo accounts: Taylor, Maya, Jordan, Sam")
    print(f"  Data: {args.data}")
    print("  Press Ctrl+C to stop.\n", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
