# Thai Lottery Tracker

A one-page web app that tracks Thai Government Lottery results since September 2015.
It shows digit frequency for each position, gives 5 picks for the next draw, and
backtests the picking methods against past draws.

## Files

| File | What it does |
|---|---|
| `index.html` | The whole app (layout, charts, calculations) |
| `data.js` | All draw results. Replaced by `update_data.py` |
| `update_data.py` | Downloads the latest results and rewrites `data.js` |
| `.github/workflows/update.yml` | Runs the update every day on GitHub |

## Run on your computer

Double-click `index.html`. It opens in your browser. No install needed.

To refresh the results by hand (needs Python 3):

    python update_data.py

## Put it online free with GitHub Pages

1. Create a free account at github.com.
2. Click **New repository**, name it `thai-lottery`, set it to **Public**, click **Create**.
3. Click **uploading an existing file**, drag in every file from this folder
   (including the `.github` folder), then **Commit changes**.
4. Open **Settings → Pages**. Under *Branch* choose `main` and `/ (root)`, click **Save**.
5. Wait about 1 minute. Your site is at `https://YOUR-NAME.github.io/thai-lottery/`.
6. Open the **Actions** tab, click **Update lottery results → Run workflow** once to test it.
   After that it runs by itself every evening and adds new draws.

## Data source

Results come from the public archive
https://github.com/vicha-w/thai-lotto-archive (compiled from Sanook and Kapook).
If that archive stops updating, `update_data.py` keeps the old data and the
app keeps working with it.

## A note on the picks

Every Thai lottery number has the same chance in every draw. The picks show
which digits came up most in the past; the backtest on the page shows that
no method has beaten luck.
