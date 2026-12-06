"use strict";
(() => {
  const stop = new Set("a an the and or of for in to with i my me need needs looking please any some at would like".split(" "));
  const aliases = {textbook:"book",textbooks:"book",books:"book",calculators:"calculator",calc:"calculator",notebooks:"notebook",pens:"pen",pencils:"pencil",stationary:"stationery",maths:"math",mathematics:"math",backpack:"bag",backpacks:"bag",bags:"bag",plants:"plant"};
  const MIN = 2 / 3 - 1e-9; // at least two thirds of the need's keywords must be covered
  function keywords(text) { return new Set((String(text ?? "").toLowerCase().normalize("NFKC").match(/[\p{L}\p{N}]+/gu) || []).filter(w => !stop.has(w)).map(w => Object.hasOwn(aliases, w) ? aliases[w] : w)); }
  function findMatches(need, items) {
    if (!need || need.status !== "open") return [];
    const words = keywords(need.name); if (!words.size) return [];
    return items.filter(i => i.status === "available" && i.category === need.category && i.ownerId !== need.requestedBy).map(item => {
      const have = keywords(item.name + " " + item.description);
      return { item, coverage: [...words].filter(w => have.has(w)).length / words.size };
    }).filter(m => m.coverage >= MIN).sort((a, b) => b.coverage - a.coverage).map(({ item, coverage }) => ({ item, score: Math.round(coverage * 100) }));
  }
  window.findMatches = findMatches;
  if (typeof module !== "undefined") module.exports = findMatches;
})();
