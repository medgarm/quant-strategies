---
name: jegadeesh-short-reversal
description: Short-horizon (weekly) contrarian reversal on individual large-cap US stocks, long last week's losers and short last week's winners. Use when the user asks for short-term mean reversion, contrarian trading, or the Jegadeesh/Lehmann reversal anomaly.
---

# jegadeesh-short-reversal

## Who studied it

Narasimhan Jegadeesh (1990, Journal of Finance, "Evidence of Predictable Behavior of Security Returns") found negative serial correlation in individual stock returns at short lags and built decile portfolios from it. Bruce Lehmann (1990, Quarterly Journal of Economics, NBER Working Paper 2533, "Fads, Martingales, and Market Efficiency") ran the specific test this strategy copies: a weekly zero-cost portfolio, long last week's losers and short last week's winners.

## In their own words

`www.nber.org` is not reachable from this environment, so no exact quote is given. Secondary sources describe Lehmann's result as weekly contrarian profits that survive bid-ask bounce and thin-trading adjustments, and Jegadeesh's as abnormal returns on the extreme decile portfolios averaging 2.49% a month over 1934-87 (monthly, not weekly, horizon).
> [Jegadeesh 1990, Journal of Finance (RePEc record)](https://econpapers.repec.org/RePEc:bla:jfinan:v:45:y:1990:i:3:p:881-98)
> [Lehmann 1990, "Fads, Martingales, and Market Efficiency" (NBER Working Paper 2533)](https://www.nber.org/papers/w2533)

## The rules

1. Every 5 trading days, rank each stock by its trailing `--lookback-days` return (default 5, i.e. the past week).
2. Weight = rank minus the average rank, sign flipped: the biggest losers get the largest long weight, the biggest winners the largest short weight. Scaled to $1 long and $1 short.
3. `--sector-neutral` demeans each stock's past return against its own sector (the `SECTOR` map in `_lib/universes.py`) before ranking, so the bet is on stock-specific reversal, not "short the sector that went up."
4. `--skip-days` skips that many most recent days before ranking, the usual fix for bid-ask bounce biasing the signal.
5. No stop, no pyramiding. The position is fully replaced at every rebalance.

## Data

yfinance adjusted close for the 65-stock `SP65` list in `_lib/universes.py` (today's mega caps; survivor-biased, same as every other sector-hedged strategy here). Ken French's daily short-term reversal factor (`F-F_ST_Reversal_Factor_daily_CSV.zip`) is pulled only for a correlation sanity check.

## Run

```bash
pip install -r strategies/requirements.txt
python strategies/jegadeesh-short-reversal/strategy.py
python strategies/jegadeesh-short-reversal/strategy.py --sector-neutral --lookback-days 10
```

## Read the output

CAGR/Vol/Sharpe/MaxDD/turnover table, a note with the correlation to Ken French's own ST_Rev factor (checks the signal is the same one the literature studied), then the current long/short book.

## Verdict (tested 2026-12-31, cost 5 bps, SP65, 2012-2026)

Gross of cost the signal is real: 2.7% CAGR / 0.25 Sharpe raw, 3.9% CAGR / 0.43 Sharpe sector-neutral, correlation 0.45-0.52 with Ken French's ST_Rev factor. Turnover is 65-134x of capital a year because the whole $1/$1 book turns over weekly. At a realistic 5 bps one-way cost this flips to **-2.8% to -4.0% CAGR, Sharpe -0.19 to -0.33**, in the full 2012-2026 sample and in every sub-period checked (2019-2026, 2023-2026) and every lookback tried (5, 10, 20 days). The edge is real; on this universe, at this turnover, transaction costs eat all of it and then some.

**KILLED.** Not cleared for paper. A lower-turnover implementation (longer holding period, smaller universe of less liquid names where the anomaly is reported larger, or netting trades against another weekly-rebalanced strategy) might survive, but that is a different, untested strategy, not this one.

## Source

Jegadeesh, N. (1990). "Evidence of Predictable Behavior of Security Returns." *Journal of Finance* 45(3), 881-898.
Lehmann, B. (1990). "Fads, Martingales, and Market Efficiency." *Quarterly Journal of Economics* 105(1), 1-28. NBER Working Paper 2533.
