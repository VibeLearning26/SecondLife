"use strict";
/* SecondLife vector art library — hand-built ink illustrations for listings.
   Each entry: label (shown in the picker), cat (category it belongs to),
   kw (keywords that auto-match it to an item's name/description),
   svg (inner markup, 96x96 viewBox; ink fill is inherited from CSS,
   white paths/strokes add the details). */
window.SLART = (() => {
  const LIB = {
    /* ---- Books ---- */
    textbook: {
      label: "Textbook", cat: "Books", kw: ["textbook", "calculus", "maths", "math", "edition", "stewart", "physics", "course"],
      svg: '<path d="M22 10h42a8 8 0 018 8v60a8 8 0 01-8 8H22a8 8 0 01-8-8V18a8 8 0 018-8z"/><path d="M30 18h32v60H30z" fill="#fff" fill-opacity=".9"/><path d="M36 30h20M36 40h20M36 50h12" stroke="#07140d" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M50 18h10v22l-5-6-5 6z"/>'
    },
    chembook: {
      label: "Chemistry book", cat: "Books", kw: ["chemistry", "organic", "clayden", "chem", "lab"],
      svg: '<path d="M24 8h48a8 8 0 018 8v64a8 8 0 01-8 8H24a8 8 0 01-8-8V16a8 8 0 018-8z"/><path d="M24 16h48v56H24z" fill="#fff" fill-opacity=".9"/><path d="M41 22h14" stroke="#07140d" stroke-width="6" stroke-linecap="round"/><path d="M44 24h8v12l10 22a7 7 0 01-6 10H40a7 7 0 01-6-10l10-22z"/><circle cx="44" cy="58" r="3" fill="#fff"/><circle cx="51" cy="62" r="2.4" fill="#fff"/><circle cx="47" cy="51" r="2" fill="#fff"/>'
    },
    novels: {
      label: "Novel set", cat: "Books", kw: ["novel", "fiction", "fantasy", "story", "trilogy", "book set", "paperback"],
      svg: '<path d="M22 16h52a6 6 0 016 6v12a6 6 0 01-6 6H22a6 6 0 01-6-6V22a6 6 0 016-6z" fill-opacity=".5"/><path d="M70 24h4v8h-4z" fill="#fff" fill-opacity=".8"/><path d="M16 34h58a6 6 0 016 6v12a6 6 0 01-6 6H16a6 6 0 01-6-6V40a6 6 0 016-6z" fill-opacity=".78"/><path d="M68 42h4v8h-4z" fill="#fff" fill-opacity=".8"/><path d="M20 54h56a6 6 0 016 6v12a6 6 0 01-6 6H20a6 6 0 01-6-6V60a6 6 0 016-6z"/><path d="M70 62h4v8h-4z" fill="#fff"/><path d="M26 66h22" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
    },
    coding: {
      label: "Coding book", cat: "Books", kw: ["python", "programming", "java", "javascript", "coding", "automate", "developer", "code"],
      svg: '<path d="M24 8h48a8 8 0 018 8v64a8 8 0 01-8 8H24a8 8 0 01-8-8V16a8 8 0 018-8z"/><path d="M24 16h48v56H24z" fill="#fff" fill-opacity=".9"/><path d="M38 36l-10 10 10 10M58 36l10 10-10 10M53 30l-10 32" stroke="#07140d" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    },
    /* ---- Electronics ---- */
    calculator: {
      label: "Scientific calculator", cat: "Electronics", kw: ["calculator", "casio", "fx-991", "scientific"],
      svg: '<path d="M30 8h36a8 8 0 018 8v64a8 8 0 01-8 8H30a8 8 0 01-8-8V16a8 8 0 018-8z"/><path d="M30 18h36v14H30z" fill="#fff"/><path d="M36 25h14" stroke="#07140d" stroke-width="3" stroke-linecap="round"/><circle cx="36" cy="44" r="4.5" fill="#fff"/><circle cx="48" cy="44" r="4.5" fill="#fff"/><circle cx="60" cy="44" r="4.5" fill="#fff"/><circle cx="36" cy="56" r="4.5" fill="#fff"/><circle cx="48" cy="56" r="4.5" fill="#fff"/><circle cx="60" cy="56" r="4.5" fill="#fff"/><circle cx="36" cy="68" r="4.5" fill="#fff"/><circle cx="48" cy="68" r="4.5" fill="#fff"/><circle cx="60" cy="68" r="4.5" fill="#fff"/>'
    },
    graphcalc: {
      label: "Graphing calculator", cat: "Electronics", kw: ["ti-84", "ti84", "ti-83", "graphing", "graph calc"],
      svg: '<path d="M12 22h72a8 8 0 018 8v36a8 8 0 01-8 8H12a8 8 0 01-8-8V30a8 8 0 018-8z"/><path d="M18 30h40v20H18z" fill="#fff"/><path d="M22 46c7-13 13-8 19-14s10-2 13 2" stroke="#07140d" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M18 56h68v8H18z" fill="#fff" fill-opacity=".45"/><circle cx="68" cy="36" r="3.4" fill="#fff"/><circle cx="79" cy="36" r="3.4" fill="#fff"/><circle cx="68" cy="46" r="3.4" fill="#fff"/><circle cx="79" cy="46" r="3.4" fill="#fff"/>'
    },
    headset: {
      label: "Gaming headset", cat: "Electronics", kw: ["headset", "headphone", "gaming", "mic", "earphone", "audio"],
      svg: '<path d="M20 54V46a28 28 0 0156 0v8" stroke="#07140d" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M12 50h16v26a6 6 0 01-6 6h-4a6 6 0 01-6-6z"/><path d="M68 50h16v26a6 6 0 01-6 6h-4a6 6 0 01-6-6z"/><path d="M18 56h4v14h-4z" fill="#fff"/><path d="M74 56h4v14h-4z" fill="#fff"/><path d="M28 76q-2 8 10 8" stroke="#07140d" stroke-width="5" fill="none" stroke-linecap="round"/><circle cx="41" cy="84" r="4.5"/>'
    },
    laptop: {
      label: "Laptop", cat: "Electronics", kw: ["laptop", "computer", "macbook", "notebook pc", "pc"],
      svg: '<path d="M24 16h48a4 4 0 014 4v38H20V20a4 4 0 014-4z"/><path d="M28 24h40v28H28z" fill="#fff"/><path d="M34 34h20M34 44h14" stroke="#07140d" stroke-width="3.5" stroke-linecap="round"/><path d="M14 58h68l6 10a5 5 0 01-4 8H12a5 5 0 01-4-8z"/><path d="M42 62h12v4H42z" fill="#fff"/>'
    },
    camera: {
      label: "Camera", cat: "Electronics", kw: ["camera", "dslr", "photo", "lens", "photography"],
      svg: '<path d="M34 14h24a4 4 0 014 4v6H30v-6a4 4 0 014-4z"/><path d="M12 24h72a8 8 0 018 8v36a8 8 0 01-8 8H12a8 8 0 01-8-8V32a8 8 0 018-8z"/><circle cx="48" cy="48" r="17" fill="#fff"/><circle cx="48" cy="48" r="9"/><circle cx="74" cy="36" r="4" fill="#fff"/>'
    },
    /* ---- Bags ---- */
    backpack: {
      label: "Backpack", cat: "Bags", kw: ["backpack", "rucksack", "laptop sleeve", "school bag"],
      svg: '<rect x="28" y="6" width="14" height="28" rx="7"/><rect x="54" y="6" width="14" height="28" rx="7"/><path d="M22 30h52v38a10 10 0 01-10 10H32a10 10 0 01-10-10z"/><path d="M25 40q23 8 46 0" stroke="#fff" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-dasharray="1 6"/><path d="M34 52h28a4 4 0 014 4v12a4 4 0 01-4 4H34a4 4 0 01-4-4V56a4 4 0 014-4z" fill="#fff"/><path d="M42 52h12v9H42z"/>'
    },
    tote: {
      label: "Tote bag", cat: "Bags", kw: ["tote", "shopping bag", "canvas bag", "carry bag", "jute"],
      svg: '<path d="M34 38V28a14 14 0 0128 0v10" stroke="#07140d" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M18 38h60l6 32a8 8 0 01-8 9H20a8 8 0 01-8-9z"/><path d="M14 52h68v10H14z" fill="#fff" fill-opacity=".9"/>'
    },
    /* ---- Stationery ---- */
    sketchset: {
      label: "Pencils & sketchbook", cat: "Stationery", kw: ["pencil", "sketch", "draw", "graphite", "sketchbook", "art set", "charcoal"],
      svg: '<path d="M16 48h40a6 6 0 016 6v22a6 6 0 01-6 6H16a6 6 0 01-6-6V54a6 6 0 016-6z"/><path d="M22 56h28v18H22z" fill="#fff"/><path d="M28 62h16M28 70h10" stroke="#07140d" stroke-width="3" stroke-linecap="round"/><path d="M60 2l12 12-46 46-12-12z"/><path d="M60 2l12 12-5 5-12-12z" fill="#fff"/><path d="M26 60L12 74l2 4 4 1 12-13z" fill="#fff" fill-opacity=".95"/>'
    },
    pens: {
      label: "Pen cup", cat: "Stationery", kw: ["pen", "marker", "highlighter", "ruler", "desk organizer", "stationery set"],
      svg: '<g transform="rotate(-12 48 48)"><rect x="30" y="10" width="8" height="36" rx="3"/><rect x="46" y="6" width="8" height="40" rx="3"/><rect x="62" y="12" width="8" height="34" rx="3"/><rect x="30" y="10" width="8" height="8" rx="3" fill="#fff"/><rect x="46" y="6" width="8" height="8" rx="3" fill="#fff"/><rect x="62" y="12" width="8" height="8" rx="3" fill="#fff"/></g><path d="M26 44h44l-5 34a8 8 0 01-8 8H39a8 8 0 01-8-8z"/><path d="M28 54h40l-1 8H29z" fill="#fff"/>'
    },
    /* ---- Clothing ---- */
    hoodie: {
      label: "Hoodie", cat: "Clothing", kw: ["hoodie", "sweatshirt", "jacket", "sweater", "pullover"],
      svg: '<path d="M30 32a18 18 0 0136 0v2q-8 6-18 6t-18-6z"/><path d="M32 30Q16 28 10 38L2 54l12 10 6-6v22a4 4 0 004 4h48a4 4 0 004-4V58l6 6 12-10-8-16Q80 28 64 30 58 44 48 44T32 30z"/><path d="M42 38v10M54 38v10" stroke="#fff" stroke-width="3" stroke-linecap="round"/><circle cx="42" cy="50" r="2.6" fill="#fff"/><circle cx="54" cy="50" r="2.6" fill="#fff"/><path d="M32 62h32v12a2 2 0 01-2 2H34a2 2 0 01-2-2z" fill="#fff"/>'
    },
    tee: {
      label: "T-shirt", cat: "Clothing", kw: ["t-shirt", "tshirt", "shirt", "tee", "top"],
      svg: '<path d="M34 32Q18 30 12 40L4 56l12 10 6-6v20a4 4 0 004 4h44a4 4 0 004-4V60l6 6 12-10-8-16Q74 30 62 32q-7 10-14 10t-14-10z"/><path d="M34 32q7 10 14 10t14-10" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="48" cy="54" r="8" fill="#fff"/><path d="M40 68h16" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
    },
    sneakers: {
      label: "Sneakers", cat: "Clothing", kw: ["shoes", "sneakers", "trainers", "footwear", "running"],
      svg: '<path d="M8 66q0-18 16-20l10 10q6-16 20-14l8 2q16 4 30 22z"/><path d="M8 66h78a6 6 0 016 6v4a6 6 0 01-6 6H14a6 6 0 01-6-6z"/><path d="M42 48l10 4M38 56l12 4" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/><path d="M20 76h6M32 76h6M44 76h6M56 76h6M68 76h6" stroke="#fff" stroke-width="3" stroke-linecap="round"/>'
    },
    /* ---- Plants ---- */
    succulent: {
      label: "Succulent in a pot", cat: "Plants", kw: ["succulent", "clay pot", "cactus", "desk plant", "aloe"],
      svg: '<path d="M18 44q13 1 18 12l-3 9-12-4q-7-10-3-17z" fill-opacity=".55"/><path d="M78 44q-13 1-18 12l3 9 12-4q7-10 3-17z" fill-opacity=".55"/><path d="M28 26q12 4 15 16l-5 9-11-7q-4-12 1-18z"/><path d="M68 26q-12 4-15 16l5 9 11-7q4-12-1-18z"/><path d="M48 14q9 10 7 22l-7 8-7-8q-2-12 7-22z"/><path d="M48 22v20" stroke="#fff" stroke-width="2" stroke-linecap="round"/><path d="M26 56h44a4 4 0 014 4v4H22v-4a4 4 0 014-4z"/><path d="M30 64h36l-4 20a6 6 0 01-6 6H40a6 6 0 01-6-6z"/>'
    },
    fern: {
      label: "Potted fern", cat: "Plants", kw: ["fern", "monstera", "indoor plant", "potted", "green plant", "snake plant"],
      svg: '<path d="M48 54C46 36 34 26 20 22" stroke="#07140d" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M48 54C50 32 62 20 74 18" stroke="#07140d" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M48 54C48 30 48 18 48 8" stroke="#07140d" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M48 54C50 40 62 34 76 34" stroke="#07140d" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M34 32l-8-6M40 28l-5-9M28 40l-7-4M44 20l-6-7M52 20l6-7M40 40l9-2M56 40l9-2M66 26l8-5M70 42l9 1" stroke="#07140d" stroke-width="3.2" stroke-linecap="round"/><path d="M26 56h44a4 4 0 014 4v4H22v-4a4 4 0 014-4z"/><path d="M30 64h36l-4 20a6 6 0 01-6 6H40a6 6 0 01-6-6z"/>'
    },
    /* ---- Other ---- */
    badminton: {
      label: "Badminton racket", cat: "Other", kw: ["badminton", "racket", "racquet", "shuttle", "shuttlecock"],
      svg: '<ellipse cx="36" cy="34" rx="21" ry="25"/><path d="M22 22h28M22 34h28M22 46h28M28 14v40M36 12v44M44 14v40" stroke="#fff" stroke-width="2.2" fill="none"/><path d="M52 50l26 26" stroke="#07140d" stroke-width="7" stroke-linecap="round"/><path d="M64 62l12 12" stroke="#07140d" stroke-width="11" stroke-linecap="round"/><path d="M76 10L62 30l14 4 8-10z"/><path d="M72 24l6-8M68 28l4-6" stroke="#fff" stroke-width="2" stroke-linecap="round"/><circle cx="64" cy="33" r="6"/>'
    },
    lamp: {
      label: "Desk lamp", cat: "Other", kw: ["lamp", "desk light", "light", "torch"],
      svg: '<ellipse cx="28" cy="82" rx="18" ry="5"/><path d="M28 80V56" stroke="#07140d" stroke-width="5" stroke-linecap="round"/><path d="M28 56l30-22" stroke="#07140d" stroke-width="5" stroke-linecap="round"/><circle cx="28" cy="56" r="4"/><circle cx="58" cy="34" r="4"/><path d="M54 14l28 10-12 22-28-10z"/><circle cx="66" cy="52" r="5" fill="#fff"/><path d="M58 62l-4 8M67 64v10M75 60l6 6" stroke="#07140d" stroke-width="3" stroke-linecap="round"/>'
    },
    kettle: {
      label: "Kettle", cat: "Other", kw: ["kettle", "boiler", "hot water", "tea", "coffee"],
      svg: '<path d="M32 44L16 26l-8 8 16 16z"/><path d="M30 34h36a10 10 0 0110 10v14a12 12 0 01-12 12H32a12 12 0 01-12-12V44a10 10 0 0110-10z"/><path d="M72 42q16 10 0 20" stroke="#07140d" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M34 28h28v6H34z"/><circle cx="48" cy="24" r="4"/><path d="M22 70h52v6a4 4 0 01-4 4H26a4 4 0 01-4-4z"/><path d="M44 44h8v18h-8z" fill="#fff"/>'
    },
    umbrella: {
      label: "Umbrella", cat: "Other", kw: ["umbrella", "rain", "raincoat"],
      svg: '<path d="M10 52a38 38 0 0176 0c-6-5-13-5-19 0-6-7-13-7-19 0-6-7-13-7-19 0-6-5-13-5-19 0z"/><path d="M48 14v38M27 21l-9 30M69 21l9 30" stroke="#fff" stroke-width="2.5" fill="none"/><path d="M48 52v26a8 8 0 01-16 0" stroke="#07140d" stroke-width="5" fill="none" stroke-linecap="round"/>'
    },
    box: {
      label: "Box of goodies", cat: "Other", kw: ["box", "bundle", "misc", "assorted", "stuff"],
      svg: '<path d="M18 46h60l-6-16H24z"/><path d="M18 46L6 30h16z"/><path d="M78 46l12-16H74z"/><path d="M18 46h60v30a6 6 0 01-6 6H24a6 6 0 01-6-6z"/><path d="M48 76q-16-11-16-22a9 9 0 0116-6 9 9 0 0116 6q0 11-16 22z" fill="#fff"/>'
    },
    /* picker: let the app choose */
    auto: {
      label: "Auto-match", cat: "", kw: [],
      svg: '<path d="M22 74l34-34" stroke="#07140d" stroke-width="7" stroke-linecap="round"/><path d="M64 10l4 10 10 4-10 4-4 10-4-10-10-4 10-4z"/><path d="M84 44l2.5 6 6 2.5-6 2.5-2.5 6-2.5-6-6-2.5 6-2.5z"/><circle cx="48" cy="16" r="3"/>'
    }
  };
  const DEF = { Books: "textbook", Electronics: "laptop", Bags: "backpack", Stationery: "pens", Clothing: "tee", Plants: "succulent", Other: "box" };
  const keys = Object.keys(LIB).filter(k => k !== "auto");

  function svg(key) {
    const a = LIB[key] || LIB.box;
    return '<svg viewBox="0 0 96 96" aria-hidden="true" focusable="false">' + a.svg + "</svg>";
  }
  /* best illustration for an item: explicit pick wins, then keyword scoring, then category default */
  function pick(item) {
    if (item && LIB[item.art] && item.art !== "auto") return item.art;
    const txt = item ? (item.name + " " + (item.description || "") + " " + item.category).toLowerCase() : "";
    let best = null, score = 0;
    for (const k of keys) {
      let s = 0;
      for (const w of LIB[k].kw) if (txt.includes(w)) s += w.length > 4 ? 2 : 1;
      if (s > score) { score = s; best = k; }
    }
    return best || DEF[item && item.category] || "box";
  }
  /* picker options for a category, auto first */
  function options(cat) {
    return [{ key: "auto", label: "Auto-match" }].concat(
      keys.filter(k => LIB[k].cat === cat).map(k => ({ key: k, label: LIB[k].label }))
    );
  }
  return { LIB, DEF, keys, svg, pick, options };
})();
