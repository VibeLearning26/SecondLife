# SecondLife

Don't throw it away. Pass it forward. A campus exchange: give, sell, or rent items, post needs, get matched, reserve, hand over, and watch the community tree grow.

Static site (HTML, CSS, vanilla JS). Data lives in the browser (`localStorage`, key `secondlife_v3`) and syncs across tabs. Profiles (Asha, Ben, Chloe) are simulated with the switcher. There are no accounts or cross-device sharing; that needs a backend.

## Run
`npm start` then open http://127.0.0.1:8000. Test the logic with `npm test` (Node 18+).

## Deploy
Push to `main`; `.github/workflows/pages.yml` tests and publishes to GitHub Pages. Any static host (Netlify, Vercel, Cloudflare Pages) also works: serve the folder as is.

## Flow
1. List an item as **Give away**, **Sell**, or **Rent out** (priced offers show ₹ on the card; Explore filters by offer type). Every listing gets an illustration from the vector library — auto-matched from its name and description, or chosen in the Artwork picker; the seeds each have one assigned.
2. Post a need (Post a Need), then Matching shows items with a score (needs at least 2/3 keyword coverage and the same category).
3. Request the item (buyers request to buy; renters pick 1–30 days and see the live total before confirming). It becomes reserved and linked to the need. Payment, if any, happens at pickup.
4. Either side may cancel. Only the donor confirms the handover, which fulfills the need and grows a leaf; a rental goes **on loan** with a return date instead.
5. Only the owner confirms a rental return: the item goes back on the shelf, can be rented again, and the leaf count stays unchanged.
6. Click a leaf in Impact to see who gave, sold, or lent what to whom.

## Files
| File | Role |
| --- | --- |
| `index.html`, `style.css` | Interface |
| `js/storage.js` | Data, validation, locked transitions, in-memory fallback |
| `js/matching.js` | Match scoring |
| `js/fx.js` | Hero physics, story scroll, particles, reveals |
| `js/art.js` | Vector art library (23 ink illustrations) + auto-match by keywords |
| `js/app.js` | Rendering and actions |
| `tests/run.js` | Logic tests |
