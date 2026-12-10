# Bonus Bet Optimizer

Finds the best way to use a sportsbook bonus bet or profit boost:

- **Best to hedge**: guaranteed profit by betting the other side at another book, with exact stakes.
- **Best to ride**: prices that beat the fair (no-vig) line, ranked by expected value.
- **Manual calculator**: for books that aren't in the odds feed.

Live page: https://fconger2.github.io/Bonus-Bet-Optimizer/

## Use

Open the page, go to **Settings**, paste your Odds API key once (it's saved in that browser only, never in this repo), pick the promo and tap **Scan**.

## Local version (backup)

The `local` folder runs the same page on your PC through a small Python helper. Put the folder anywhere and double-click `Start Optimizer.bat`.
