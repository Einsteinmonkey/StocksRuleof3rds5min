# Stocks Rule of Thirds — 5 minutes

One responsive GitHub Pages dashboard for NVDA, NVDL, TSLL and XRPZ (Franklin XRP ETF). Adapted from BTCRuleof3rds4hrs. Each ticker has the latest completed regular-session five-minute candle and the last 20 available closed candles. The browser checks for published data every 30 seconds. GitHub Actions requests new data every five minutes during the US regular trading session (plus a brief close buffer). Holidays, early closes and daylight saving use the XNYS exchange calendar. Prices are USD, to three decimals. Candle times are New York time (ET).

## Setup

1. Create an empty GitHub repository named `StocksRuleof3rds5min` (do not initialize it with a README if pushing via Git). Extract this ZIP and push all its contents, including `.github/workflows/update-rule-of-thirds.yml`, to the `main` branch. Do not upload this ZIP itself.
2. Repository Settings > Pages > Build and deployment > Source: **GitHub Actions**. Under Settings > Actions > General, ensure actions are enabled and repository policies permit workflow writes. The workflow declares the permissions it needs.
3. Under Actions, select **Stocks Rule of Thirds (5 min)** > Run workflow > main > Run workflow. This publishes the empty dashboard if no feed is authorized yet.
4. Market data: create an Alpaca account/paper trading API key at https://alpaca.markets/ if eligible. **Confirm that your account/feed permits public display and redistribution of these candle prices and derived levels before publishing any market data to a public repo/site.** Free personal market data access does not itself establish public redistribution rights. If you cannot obtain authorization, do not turn on the public data publishing variable; use a private/local dashboard with a properly licensed feed instead. GitHub Pages URLs and committed JSON may be publicly accessible even if you don't advertise them.
5. Repository Settings > Secrets and variables > Actions > Secrets > New repository secret. Create `ALPACA_KEY_ID` and `ALPACA_SECRET_KEY` with the two values from your Alpaca account. Do not paste keys into source files, issues, or public chat.
6. In the **Variables** tab, create `DATA_MODE` with one of the values below. Once you have public display and redistribution authorization, create `PUBLIC_DATA_AUTHORIZED` with value `true`. Then run the workflow manually again. The initial deployment can be done without any keys or authorization.
7. Open Settings > Pages to find the deployed URL. Expected for the original username: https://einsteinmonkey.github.io/StocksRuleof3rds5min/ . Check the Actions run and compare the latest candle times and price levels with the equivalent feed in your charting tool.

### Feed options

- `iex` (default): Alpaca Basic real-time IEX-only data where available; not consolidated prices. Thinly traded instruments may have missing five-minute bars. High/low may differ from your broker.
- `sip_delayed`: consolidated SIP data, intentionally at least 15 minutes delayed, for eligible accounts with historical SIP access.
- `sip`: consolidated SIP real-time data for accounts with the required subscription and permissions.

The workflow excludes candles not closed at the cutoff (30-second finalization buffer, plus 15 minutes for delayed SIP). No fabricated bars. Latest successful data stays visible with warnings after provider errors. The page compares the latest candle timestamp to the expected completed candle, taking market sessions and configured delay into account. GitHub's schedule is best-effort; delays and skipped runs can occur. There is no guarantee of exact five-minute data delivery, and this is not a low-latency trading system. Public scheduled workflows may be disabled after 60 days of inactivity. If data stops updating, inspect Actions and re-enable if necessary. A delayed or partial feed should not be treated as equivalent to consolidated live prices.

## Formula (unchanged from the BTC repository)

Range = high − low; one third = range / 3; level 1 = low + one third; level 2 = low + two thirds; level 3 = high. Level 2 is 66.7%, not the 50% midpoint. Uses the full wick-to-wick range. No trading signals or chart links.

## Local testing

`python -m pip install -r requirements.txt` and `python -m unittest discover -s tests -v`.
To preview the empty interface, run `python -m http.server 8000` in the repository and open http://localhost:8000. No sample or fictional data is supplied as live data.

## Files

- `index.html`: dashboard; polls same-origin JSON.
- `calculate_rule_of_thirds.py`: Alpaca historical bars, calendar filtering and calculation.
- `results/latest.json`: initial empty data / subsequently updated by Actions.
- `.github/workflows/update-rule-of-thirds.yml`: automatic calculation, data commit and explicit Pages deployment.
- `requirements.txt`, `tests/`: calendar dependency and offline tests.

Data API: https://docs.alpaca.markets/us/reference/stockbarsingle-1
Feed plans: https://docs.alpaca.markets/us/docs/about-market-data-api
Pages setup: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
