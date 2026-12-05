"use strict";
// Resolve the ranked, server-validated matches for the signed-in receiver.
window.matchesFor = (state, need) => (state.matches[need.id] || [])
  .map(match => ({item: state.items.find(i => i.id === match.itemId), score: match.score}))
  .filter(match => match.item && match.item.status === "available");