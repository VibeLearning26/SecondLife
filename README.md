# SecondLife

Don't throw it away. Pass it forward. A campus exchange: give items, post needs, get matched, reserve, hand over, and watch the community tree grow.

Static site (HTML, CSS, vanilla JS). Data lives in the browser (`localStorage`, key `secondlife_v2`) and syncs across tabs. Profiles (Asha, Ben, Chloe) are simulated with the switcher. There are no accounts or cross-device sharing; that needs a backend.

## Run
`npm start` then open http://127.0.0.1:8000. Test the logic with `npm test` (Node 18+).

## Deploy
Push to `main`; `.github/workflows/pages.yml` tests and publishes to GitHub Pages. Any static host (Netlify, Vercel, Cloudflare Pages) also works: serve the folder as is.

## Flow
1. Post a need (Post a Need), then Matching shows items with a score (needs at least 2/3 keyword coverage and the same category).
2. Request the item. It becomes reserved and linked to the need.
3. Either side may cancel. Only the donor confirms the handover, which marks the item reused, the need fulfilled, and grows a leaf.
4. Click a leaf in Impact to see who gave what to whom.

## Files
| File | Role |
| --- | --- |
| `index.html`, `style.css` | Interface |
| `js/storage.js` | Data, validation, locked transitions, in-memory fallback |
| `js/matching.js` | Match scoring |
| `js/fx.js` | Hero physics, story scroll, particles, reveals |
| `js/app.js` | Rendering and actions |
| `tests/run.js` | Logic tests |
