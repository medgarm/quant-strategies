"""52-week high momentum (George & Hwang 2004, Journal of Finance) on a large-cap US stock list.

Each month: rank stocks by price / trailing 252-day high, weight = rank minus the average rank,
scaled to $1 long and $1 short. Long the names closest to their 52-week high, short the names
furthest below theirs. A different signal from aqr-momentum-rank's cumulative past return, though
the literature finds the two overlap a lot in which names they pick.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from _lib import bt, cli, data
from _lib.universes import SP65

SLUG = "george-hwang-52-week-high"


def high52_ratio(px, dates, window=252):
    ratio = px / px.rolling(window, min_periods=window).max()
    return ratio.reindex(dates)


def high52_weights(px, dates, window=252):
    s = high52_ratio(px, dates, window)
    z = s.rank(axis=1)
    dz = z.sub(z.mean(axis=1), axis=0)
    c = 1.0 / dz.clip(lower=0).sum(axis=1)                      # $1 long, $1 short
    return dz.mul(c, axis=0).where(s.notna())                   # long near the high, short far below it


def main():
    p = cli.parser(__doc__, "2012-01-01", SP65)
    p.add_argument("--window", type=int, default=252, help="trailing high window in trading days (default 252, ~52 weeks)")
    args = p.parse_args()
    tick = cli.tickers(args)
    start = pd.Timestamp(args.start)
    px = data.prices(tick, (start - pd.DateOffset(months=15)).strftime("%Y-%m-%d"))
    rets = px.pct_change()
    dates = bt.rebalance_dates(px.index, start)
    W = high52_weights(px, dates, args.window)
    ret, to = bt.run_weights(rets, W, args.cost_bps)
    print(f"{px.shape[1]} stocks, price / {args.window}-day high, cost {args.cost_bps:g} bps\n")
    res = {"52-week high, long-short": (ret, to)}
    notes = ["today's mega caps only: the history is survivor-biased"]
    try:
        umd = data.ken_french("F-F_Momentum_Factor_CSV.zip").iloc[:, 0]
        m = (1 + ret).resample("ME").prod() - 1
        m.index = m.index.to_period("M")
        u = umd.copy()
        u.index = u.index.to_period("M")
        j = pd.concat([m, u], axis=1, join="inner").dropna()
        notes.append(f"correlation with Ken French UMD factor over {len(j)} months: {j.iloc[:, 0].corr(j.iloc[:, 1]):.2f}")
    except Exception as e:
        notes.append(f"Ken French UMD comparison skipped ({e.__class__.__name__})")
    bt.show(res, notes)
    d = px.index[-1:]
    w = high52_weights(px, d, args.window).iloc[0].dropna()
    pos = pd.DataFrame({"weight": w, "pct_of_52w_high": high52_ratio(px, d, args.window).iloc[0].reindex(w.index)})
    pos = pos.sort_values("weight")
    print(f"\npositions as of {d[0].date()} (top and bottom 8; negative = short)")
    print(pd.concat([pos.head(8), pos.tail(8)]).round(4).to_string())
    bt.save_positions(SLUG, pos)


if __name__ == "__main__":
    main()
