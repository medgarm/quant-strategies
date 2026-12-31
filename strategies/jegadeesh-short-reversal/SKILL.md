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

1. Every day, rank each stock by its trailing `--lookback-days` return (default 5, i.e. the past week).
2. Weight = rank minus the average rank, sign flipped: the biggest losers get the largest long weight, the biggest winners the largest short weight. Scaled to $1 long and $1 short.
3. The book actually held is the `--hold-days` trailing average of that daily signal (overlapping sub-portfolios, Jegadeesh/Titman): each day's bet ages for `--hold-days` days before it rolls off fully, so turnover falls roughly in proportion to the holding period instead of the whole book reshuffling at every rebalance.
4. `--sector-neutral` demeans each stock's past return against its own sector (the `SECTOR` map in `_lib/universes.py`) before ranking, so the bet is on stock-specific reversal, not "short the sector that went up."
5. `--skip-days` skips that many most recent days before ranking, the usual fix for bid-ask bounce biasing the signal.
6. No stop, no pyramiding.

## Data

yfinance adjusted close for the 65-stock `SP65` list in `_lib/universes.py` (today's mega caps; survivor-biased, same as every other sector-hedged strategy here). Ken French's daily short-term reversal factor (`F-F_ST_Reversal_Factor_daily_CSV.zip`) is pulled only for a correlation sanity check.

## Run

```bash
pip install -r strategies/requirements.txt
python strategies/jegadeesh-short-reversal/strategy.py
python strategies/jegadeesh-short-reversal/strategy.py --sector-neutral --hold-days 40
```

## Read the output

CAGR/Vol/Sharpe/MaxDD/turnover table, a note with the correlation to Ken French's own ST_Rev factor (checks the signal is the same one the literature studied), then the current long/short book.

## Verdict (tested 2026-12-31, SP65, 5 bps cost)

Gross of cost the signal is real: with a 1-week non-overlapping book, 2.7% CAGR / 0.25 Sharpe raw, 3.9% CAGR / 0.43 Sharpe sector-neutral, correlation 0.45-0.52 with Ken French's own ST_Rev factor. But the whole $1/$1 book turning over weekly costs 65-134x of capital a year, and at a realistic 5 bps one-way cost that flips to -2.8% to -4.0% CAGR, Sharpe -0.19 to -0.33.

`--hold-days` rebuilds the book as Jegadeesh/Titman overlapping sub-portfolios (`overlap_weights`) so turnover falls roughly in proportion to the holding period instead of the whole book reshuffling every week. That is a genuine lower-turnover version of the same signal, not a cost-model trick. It does not save the strategy: turnover falls, but the gross edge decays just as fast (by `--hold-days 60-80` it is back to ~0 gross, because the signal this strategy trades is specifically a *short*-horizon one and stretching the holding period averages it away).

Tuned properly - `--hold-days` and `--sector-neutral` grid-searched on 2012-01-01..2022-07-01 only (70% of history), the locked last 30% never opened, per `blackrock-tuner`'s rule - **every combination tried is net-negative on the tuning window** (best: hold=50, raw, Sharpe -0.22, CAGR -1.2%). Since nothing cleared tuning, the locked period was never opened. (An earlier, improper look at hold=40/sector-neutral across the full 2012-2026 sample, before this split was run, showed a misleadingly positive Sharpe of 0.17-0.18 on the post-2019 years alone - exactly the kind of in-sample-flattering number this tune/lock discipline exists to catch. It is not evidence for the strategy.)

**KILLED.** Not cleared for paper, under any tested lookback, holding period, or sector-neutral setting, on SP65.

## Universe variant: smaller, less liquid stocks

The literature says the reversal effect is biggest in small, illiquid names. `_lib/universes.py` now has `SMALLCAP`, 31 hand-picked small/mid-caps (median daily dollar volume ~1/35th of SP65's, checked 2026-12-31). Run it with:

```bash
python strategies/jegadeesh-short-reversal/strategy.py --universe AAON,ATKR,CALM,CBZ,CROX,DORM,EXLS,FELE,FORR,ROCK,HELE,HNI,HURN,ICFI,JJSF,KAI,MATX,MLI,MSM,NSSC,NWL,POWL,PRGS,SAIA,SITE,SMPL,UFPI,UFPT,WERN,WTS,ARCB --lookback-days 10 --hold-days 5 --cost-bps 10
```

`--sector-neutral` is a silent no-op here: `SECTOR` only maps the SP65 names, so nothing gets demeaned.

Tuned on 2012-07..2022-07 only (lookback and hold-days, cost fixed, not tuned, at three assumptions): best setting lookback=10d/hold=5d, Sharpe 0.92 at 5bps, 0.37 at 10bps, 0.09 (noise) at 15bps. That one setting, opened on the locked 2022-07..2026-12 data exactly once: **Sharpe 0.44 at 5bps, 0.18 at 10bps, -0.08 at 15bps** (CAGR 6.6%/1.7%/-3.0%, MaxDD -26% to -35%). Directionally consistent with tuning, not a blow-up, and the edge is real in a cost range that is plausible for a ~$20M ADV basket.

**Still not cleared for paper**, for a reason tuning/locking can't fix: this universe is hand-picked small caps that are still trading in 2026. A strategy that buys last week's biggest losers is mechanically flattered by a universe where the true disasters - the ones that fell and never came back - were excluded by construction, because I only picked names with continuous data through today. That is a different, larger problem than overfitting a parameter.

### Chasing better data (2026-12-31): two dead ends, honestly reported

**Survivorship bias.** Tried adding 12 real small-cap bankruptcies/delistings from this era (JCP, GNC, YELL, PRTY, RAD, TUEM, FTR, CHK, WE, SHLD, BBBY, DBD) to get real losers that never bounced back. Most return nothing from yfinance. Worse: the three that do return something (SHLD, BBBY, DBD) are silently serving an *unrelated new company* now listed under the recycled ticker, not the original one that went to zero - splicing that in would be actively wrong, not just unhelpful, so none were added. Stooq, the usual free source for delisted-ticker history, is unreachable from this environment (TLS connection reset even on its homepage - reads as the source blocking this environment's IP range, not a retry-able fault). A real point-in-time small-cap constituent list is a paid-vendor (CRSP/Compustat-class) problem; out of reach for a public-data-only desk.

**Execution cost.** Built a Corwin-Schultz high-low spread estimator from the OHLC data already on hand (`strategies/_lib/data.py`'s `prices(..., ohlcv=True)`, no new source needed). Finding: SMALLCAP's estimated round-trip spread is ~30-40% wider than SP65's (median 1.30% vs 0.97% over 2020-2026) - real and modest, not the order-of-magnitude gap the loose 5/10/15bps guesses implied. But the estimator's *absolute* levels (≈48bps one-way for SP65, where true spreads on these mega-caps are closer to 1-2bps) are known to overstate true quoted spread for very liquid names, because daily high-low range there is mostly ordinary volatility, not bid-ask bounce. Usable as a relative cross-universe comparison, not as a cost number to rerun the backtest with.

Net: the open question from the first pass - is the SMALLCAP result real, or an artifact of a flattering universe and a guessed cost - is still open. Nothing here moves it to cleared or to killed. Worth a second look only if real point-in-time membership or quote data turns up.

## Source

Jegadeesh, N. (1990). "Evidence of Predictable Behavior of Security Returns." *Journal of Finance* 45(3), 881-898.
Lehmann, B. (1990). "Fads, Martingales, and Market Efficiency." *Quarterly Journal of Economics* 105(1), 1-28. NBER Working Paper 2533.
