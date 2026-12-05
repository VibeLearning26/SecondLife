# SecondLife

Give, sell, or lend useful campus belongings. The seller and receiver use separate temporary accounts on one shared Python server. The browser UI uses vanilla JavaScript. Python’s standard library and SQLite handle sign-in, matching, per-account notifications, and reservations. No package installation or cloud account is needed.

## Two-laptop setup

1. Connect both laptops to the same trusted private Wi-Fi. Pick one laptop as the host. Run `ipconfig` on Windows and find the Wi-Fi adapter’s IPv4 address.
2. In the project folder on the host, run `py -3 server.py --lan YOUR_WIFI_IPV4`, substituting the address. On macOS or Linux, use `python3`. Keep this process running. It prints separate eight-character seller and receiver codes.
3. Open [the local app](http://127.0.0.1:8000/) on the host. On the other laptop use the host’s Wi-Fi address and port 8000, for example `http://192.168.1.10:8000/`. Both students must use the same server. Starting another copy on laptop two creates an independent board.
4. Choose **Sign in**, select the appropriate panel, and enter its code. A browser profile uses one role at a time. Use two separate browser profiles for a single-laptop rehearsal.
5. If the second laptop cannot connect, check the host address and use a trusted network that permits device-to-device traffic. Windows may require private-network firewall permission for Python. On a network with client isolation, a private hotspot is an alternative. The app does not modify firewall rules.

For a host-only rehearsal, run `py -3 server.py`. The original static-server command does not provide the shared service.

## Demonstrate the exchange

1. As receiver, post **Graphing calculator** in **Electronics**. Leave that laptop on any app view.
2. On the seller laptop, open **Inbox**, choose **View request**, and list the calculator as **Rent out**, at **₹25.50 per day**, with pickup at **Maths lab**.
3. On the receiver laptop, open the new notification. It includes the price and pickup point. Select **View matches**, then **Calculate rent**. For three days, verify **₹76.50** and confirm the reservation.
4. On the seller panel select **Confirm handover**. Check the return date and the fulfilled need on the receiver panel. One leaf appears on the impact tree.
5. Confirm the return as seller. The item becomes available to rent again and the leaf count stays unchanged. Refresh both laptops and verify the same result.
6. Repeat with a **Sell** offer and a **Give away** offer. Verify a fixed sale price or a zero total. Cancel a reservation before handover and check that availability returns without increasing impact.

## Demo boundaries

- The app has one temporary seller identity and one temporary receiver identity. Anyone given the same role code shares that demo account. Codes are valid for eight hours after server startup. Sessions last eight hours from sign-in. Sign-out affects the current session.
- Use trusted Wi-Fi and demo data. The local HTTP demo does not encrypt traffic. It has no payment collection, deposits, or late fees. Rental quotes span 1–30 whole days and the due date is calculated at pickup.
- In-app notifications refresh about every two seconds while the app is open. Unread notifications are retained for the next visit. There are no background OS, email, or SMS notifications.
- State is saved at `~/.secondlife/exchange.sqlite3`. Three example offers are created for a new database. Nothing is written to the old browser-local demo data, which is not imported into the shared board. A new shared board starts at zero completed handovers.
- To restart the preview, stop its server and rerun the command above. This rotates the two codes and keeps the same database. Use `--port` or `--data` to run a separate rehearsal. The optional `--code-file` writes the current codes to a private host path outside the project.

## Verification

Run `py -3 -m unittest -v test_exchange` for isolated HTTP tests of authorization, role separation, concurrent reservations, server-calculated rental totals, alert ownership, and handover/return guards. The tests create a temporary SQLite database and do not touch the demo board.

The browser files are `index.html`, `style.css`, `js/storage.js`, `js/matching.js`, and `js/app.js`. The shared service is `server.py`.