"""Run with: py -3 -m unittest test_exchange"""
import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer
from urllib.request import build_opener, HTTPCookieProcessor, Request
from urllib.error import HTTPError
import threading
import json
from server import Exchange, Handler

class SharedExchangeTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.http=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        self.http.exchange=Exchange(Path(d.name)/"test.sqlite3")
        th=threading.Thread(target=self.http.serve_forever,daemon=True);th.start()
        self.addCleanup(self.http.server_close);self.addCleanup(self.http.shutdown)
        self.guest=build_opener()
        self.seller=self.account("seller");self.receiver=self.account("receiver")
    def req(self,client,path,p=None):
        req=Request("http://127.0.0.1:%d/api/%s"%(self.http.server_port,path),None if p is None else json.dumps(p).encode(),{"Content-Type":"application/json"})
        try:
            with client.open(req) as r:return r.status,json.load(r)
        except HTTPError as e:
            with e:return e.code,json.load(e)
    def account(self,role):
        client=build_opener(HTTPCookieProcessor(CookieJar()))
        self.assertEqual(self.req(client,"login",dict(role=role,code=self.http.exchange.codes[role]))[0],200)
        return client
    def action(self,client,action,**p):return self.req(client,"action",dict(action=action,**p))
    def test_auth_and_roles(self):
        self.assertEqual(self.req(self.guest,"login",dict(role="seller",code="wrong"))[0],401)
        self.assertEqual(self.action(self.guest,"need")[0],401)
        self.assertEqual(self.action(self.receiver,"give")[0],403)
        self.assertEqual(self.action(self.seller,"need")[0],403)
        self.req(self.receiver,"logout",{})
        self.assertEqual(self.action(self.receiver,"reserve")[0],401)
        self.assertEqual(self.req(self.seller,"state")[1]["currentUserId"],"seller")
    def test_rental_and_races(self):
        s=self.action(self.receiver,"need",name="Scientific calculator",category="Electronics")[1]
        n=s["needs"][0];i=s["matches"][n["id"]][0]["itemId"]
        self.assertTrue(s["alerts"]);self.assertTrue(all(a["user"]=="receiver" for a in s["alerts"]))
        for days in [0,31,1.5,True]:
            self.assertEqual(self.action(self.receiver,"reserve",itemId=i,needId=n["id"],days=days)[0],400)
        with ThreadPoolExecutor(2) as pool:
            results=list(pool.map(lambda _:self.action(self.receiver,"reserve",itemId=i,needId=n["id"],days=3,total=1),range(2)))
        self.assertEqual(sorted(r[0] for r in results),[200,409])
        t=next(r[1]["transactions"][0] for r in results if r[0]==200)
        self.assertEqual(t["total"],7500)
        self.assertEqual(self.action(self.receiver,"complete",transactionId=t["id"])[0],403)
        self.assertEqual(self.action(self.seller,"complete",transactionId=t["id"])[0],200)
        self.assertEqual(self.action(self.seller,"complete",transactionId=t["id"])[0],409)
        self.assertEqual(self.action(self.receiver,"return",transactionId=t["id"])[0],403)
        self.assertEqual(self.action(self.seller,"return",transactionId=t["id"])[0],200)
        self.assertEqual(self.action(self.seller,"return",transactionId=t["id"])[0],409)
        s=self.req(self.receiver,"state")[1];self.assertEqual(sum(bool(t["completedAt"]) for t in s["transactions"]),1)
        self.assertEqual(s["needs"][0]["status"],"fulfilled")
        self.assertEqual(next(x["status"] for x in s["items"] if x["id"]==i),"available")
    def test_sale_price_and_alert_ownership(self):
        offer=dict(name="Geometry book",category="Books",condition="Good",description="Clean",location="Library",mode="sale")
        for value in ["-5","0","12.345","NaN"]:
            self.assertEqual(self.action(self.seller,"give",**offer,price=value)[0],400)
        self.assertEqual(self.action(self.seller,"give",**offer,price="125.50")[0],200)
        s=self.action(self.receiver,"need",name="Geometry textbook",category="Books")[1]
        a=s["alerts"][0];self.assertIn("125.50",a["message"])
        self.assertEqual(self.action(self.seller,"read",id=a["id"])[0],404)
        self.assertEqual(self.action(self.receiver,"read",id=a["id"])[1]["alerts"][0]["read"],True)
        self.assertEqual(self.req(self.guest,"state")[1]["alerts"],[])

if __name__=="__main__": unittest.main()
