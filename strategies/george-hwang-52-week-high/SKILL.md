---
name: george-hwang-52-week-high
description: Long stocks near their 52-week high, short stocks far below theirs (George & Hwang 2004). A different mechanism from standard price momentum - the signal is distance from a price anchor, not cumulative return. Use when the user asks for 52-week-high momentum or wants a second momentum signal to check against aqr-momentum-rank.
---

# george-hwang-52-week-high

## Who studied it

Thomas J. George and Chuan-Yang Hwang (2004, Journal of Finance 59(5), "The 52-Week High and Momentum Investing"). Their claim: nearness to the 52-week high explains a large share of standard momentum's profits, and does it better than past return itself.

## In their own words

No reachable host serves the paper or a verbatim copy from this environment, so no exact quote is given (same situation as `jegadeesh-short-reversal`'s citation). Secondary sources agree on the finding: combining the 52-week high price with the current price dominates the forecasting power of past return (individual or industry) for future return.
> [George & Hwang 2004, Journal of Finance (IDEAS/RePEc record)](https://ideas.repec.org/a/cuf/journl/y2017v18i2lobao.html)

## The rules

1. Every month: for each stock, `price / trailing 252-day high`.
2. Weight = rank of that ratio minus the average rank. Long the names closest to their high (ratio near 1), short the names furthest below theirs. Scaled to $1 long and $1 short.
3. No stop, no pyramiding, no sector hedge.

## Data

yfinance adjusted close for the 65-stock `SP65` list in `_lib/universes.py` (today's mega caps; survivor-biased, same caveat as every other strategy here). Ken French's momentum factor (`F-F_Momentum_Factor_CSV.zip`) for a correlation sanity check against standard momentum.

## Run

```bash
pip install -r strategies/requirements.txt
python strategies/george-hwang-52-week-high/strategy.py
```

## Read the output

CAGR/Vol/Sharpe/MaxDD/turnover table, a note on correlation with Ken French's UMD momentum factor (checks this behaves like a momentum signal, as the paper claims), then the current long/short book sorted by distance from the 52-week high.

## Verdict (tested 2026-12-31, SP65, 5 bps cost)

**Negative, and not a cost story.** Gross of cost: -6.3% CAGR, Sharpe -0.30, over 2012-2026. Turnover is low (16x/yr, monthly rebalance) so transaction cost barely moves the number (net Sharpe -0.35 at 5bps). Correlation with Ken French's UMD factor is 0.66 - it is behaving like a momentum signal, just a losing one here. Checked every sub-period: 2012-2026 Sharpe -0.35, 2019-2026 -0.37, 2023-2026 -0.54. It gets worse, not better, in the most recent years.

The likely reason: on SP65's mega-cap-tech-heavy list, "near the 52-week high" has mostly meant an already-expensive, still-compounding growth name (the long-dominant tech cohort), and "far below the high" has mostly meant a structurally lagging value/cyclical name, not a name about to mean-revert. Shorting the latter cohort through 2012-2026's growth-dominant stretches was a losing short, not a reversal trade. No tuning was done (252-day window is the paper's own definition, not fit to this data), so there is no locked-data question here - this is a direct, out-of-the-box literature test and it fails on every slice tried.

**KILLED.** Not cleared for paper. Might behave differently on a broader, less mega-cap/growth-tilted universe (e.g. an equal-weighted small/value-tilted list), but that is a different, untested strategy, not this one.

## Source

George, T. J., & Hwang, C.-Y. (2004). "The 52-Week High and Momentum Investing." *Journal of Finance* 59(5), 2145-2176.
