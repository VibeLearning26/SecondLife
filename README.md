# SecondLife

Don’t throw it away. Pass it forward.

A campus donation exchange built with HTML, CSS, vanilla JavaScript, and localStorage. The two student profiles are simulated. Use the profile switcher in a single browser for the live demo. Data stays in that browser at that site address. There is no account service or cross-device sharing.

## Run locally

In the project folder, run `py -3 -m http.server 8000 --bind 127.0.0.1` on Windows or `python3 -m http.server 8000 --bind 127.0.0.1` on macOS or Linux. Open [SecondLife](http://127.0.0.1:8000). Any static web server will work on localhost. No build or installation is needed for the app.

On the first visit the shelf has three available items and one historical sample handover. Impact starts at one. Reloading preserves data under `secondlife_v1`. Use a fresh browser profile to rehearse without touching a previous demonstration.

## Short live demo and acceptance test

1. Open Impact and note the baseline. Switch to **Student B**. Under **Post a need** enter **Algebra textbook** and choose **Books**.
2. Switch to **Student A**. Under **Give an item**, enter **Algebra book**, **Books**, **Good**, **Clean pages**, and **Library entrance**. Submit. My activity should show the available listing.
3. Switch to **Student B** and open **Post a need**. The book should show a **100% match**. Select **Reserve item** on that match so the reservation links to the need. The match should disappear.
4. Open **My activity**. B can cancel and cannot confirm the handover. Switch to **Student A** and select **Confirm handover**. The listing should show **reused**. As B, verify the need shows **fulfilled**.
5. Open **Impact**. Verify exactly one extra handover and one extra leaf. Select that leaf to see who gave the book to whom. The journey should show listed, reserved, and reused. Refresh and verify the same total, profile, and completed exchange.

## Additional checks

- Repeat steps 1–3 with another item name. Cancel before handover. The item should be available, the need open, and impact unchanged. Reserve it again. Test cancellation once as each participant.
- Reserve directly from Explore. Only available items from the other profile should have a reservation button. On handover, impact should rise once and the success message should make no claim about fulfilling a need.
- Try two matching listings for one need. An active reservation should remove the other match for that need. Repeated reservation or completion attempts should leave totals unchanged.
- Apply search and category filters together. Enter a name containing HTML characters. It should appear as literal text.
- On a narrow screen, visit every navigation destination. Each should show exactly one view without horizontal scrolling. Watch the browser console while switching profiles, submitting forms, and refreshing.

## Files

| File | Responsibility |
| --- | --- |
| `index.html` | Six views, accessible forms, navigation, and original campus illustration |
| `style.css` | Responsive layouts, typography, components, and reduced-motion support |
| `js/storage.js` | Demo initialization, validation, persistence, and exchange transitions |
| `js/matching.js` | Category, availability, ownership, synonym, and keyword coverage checks |
| `js/app.js` | Rendering, delegated actions, profile switching, journeys, and tree leaves |

Matches require at least 67% coverage of the need’s unique keywords. Impact is calculated from completed transactions. The tree displays up to the latest 30 handovers and the total includes them all.