# KisanMandi phone app (PWA) and offer comparison

KisanMandi is delivered as a Progressive Web App (PWA) through GitHub Pages. On a compatible phone browser, choose **Install app** or **Add to Home screen** to add an app icon and open it in a standalone window. After the first online visit, the static app shell and the last published price snapshot are cached for offline use. Offline cached mandi observations can be stale; the page labels them historical and shows their report date.

## Farmer steps

1. Enter the crop name and quantity to sell in quintals.
2. For each offer, enter the mandi or buyer name, offer date, offer per quintal, and commission percentage.
3. Add multiple offers for the same crop and quantity. Compare the estimated payout after commission; the highest estimate is shown first.
4. Offers are saved in local browser storage on that phone/browser, not sent to KisanMandi or synced to another device. **Start over** deletes the saved comparison. Do not enter names, phone numbers, or sensitive farm details.

Calculation: `commission per quintal = offer per quintal × commission percentage ÷ 100`; `estimated farmer payout = quantity × (offer per quintal − commission per quintal)`. For example, an offer of ₹2,000/quintal with 5% commission leaves ₹1,900/quintal; at 10 quintals the estimated payout is ₹19,000. This estimate includes only the entered commission; other deductions are not included. The commission calculation assumes the percentage is taken from the offered price. Offers are manually entered and unverified. Confirm price, quality, accepted quantity, commission, and payment with the buyer before travelling.

The historical Agmarknet section stays separate from entered offers and may be old. The planner works without the history snapshot or API key. The app uses a light colour theme and intentionally keeps the comparison form to six fields.

## Publish the update

```bash
cd /home/amarnavya/projects/kisanmandi
source .venv/bin/activate
python -m pytest -q
ruff check scripts/export_static_site.py tests/test_static_site.py
ruff format --check scripts/export_static_site.py tests/test_static_site.py
python scripts/export_static_site.py --output-dir public
git diff --check
git add scripts/export_static_site.py scripts/public_template.html scripts/pwa tests/test_static_site.py OFFER-PLANNER.md public/index.html public/prices.json public/manifest.webmanifest public/service-worker.js public/icons
git commit -m "Simplify farmer offer comparison and show payout"
git push origin main
```

The exporter reads the existing local database and makes no data.gov.in request. GitHub Pages deploys the static output after the push. PWA installation and offline caching require HTTPS; the GitHub Pages URL uses HTTPS. Verify the live URL in Chrome/Edge on Android and use the browser menu to install. iPhone/iPad users can use Safari's Share menu → Add to Home Screen. The daily WSL ingest remains separate and should remain disabled until the upstream API works.
