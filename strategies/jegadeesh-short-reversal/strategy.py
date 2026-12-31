"""Short-horizon return reversal (Jegadeesh 1990, Lehmann 1990) on a large-cap US stock list.

Each week: rank stocks on the past week's return, weight = rank minus the average rank, sign flipped
so the biggest losers are bought and the biggest winners are sold, scaled to $1 long and $1 short.
Opposite bet to aqr-momentum-rank, at a much shorter horizon and much higher turnover.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from _lib import bt, cli, data
from _lib.universes import SECTOR, SP65

SLUG = "jegadeesh-short-reversal"


def weekly_dates(index, start):
    idx = index[index >= pd.Timestamp(start)]
    return idx[::5]  # non-overlapping weekly portfolios, 5 trading days apart


def reversal_weights(px, dates, lookback=5, skip=0, sector_neutral=False):
    s = px.pct_change(lookback)
    if skip:
        s = s.shift(skip)
    s = s.reindex(dates)
    if sector_neutral:
        for members in SECTOR.values():
            cols = [c for c in members if c in s.columns]
            if cols:
                s[cols] = s[cols].sub(s[cols].mean(axis=1), axis=0)
    z = s.rank(axis=1)
    dz = z.sub(z.mean(axis=1), axis=0)
    c = 1.0 / dz.clip(lower=0).sum(axis=1)                      # $1 long, $1 short
    return (-dz).mul(c, axis=0).where(s.notna())                # sign flipped: buy losers, sell winners


def main():
    p = cli.parser(__doc__, "2012-01-01", SP65)
    p.add_argument("--lookback-days", type=int, default=5, help="past return window in trading days (default: 1 week)")
    p.add_argument("--skip-days", type=int, default=0,
                   help="skip this many most recent trading days before ranking (avoid bid-ask bounce)")
    p.add_argument("--sector-neutral", action="store_true",
                   help="demean each stock's past return against its sector before ranking")
    args = p.parse_args()
    tick = cli.tickers(args)
    start = pd.Timestamp(args.start)
    px = data.prices(tick, (start - pd.DateOffset(months=2)).strftime("%Y-%m-%d"))
    rets = px.pct_change()
    dates = weekly_dates(px.index, start)
    W = reversal_weights(px, dates, args.lookback_days, args.skip_days, args.sector_neutral)
    ret, to = bt.run_weights(rets, W, args.cost_bps)
    tag = "sector-neutral" if args.sector_neutral else "raw"
    print(f"{px.shape[1]} stocks, {args.lookback_days}-day reversal ({tag}), "
          f"skip {args.skip_days}, cost {args.cost_bps:g} bps\n")
    res = {f"Reversal {args.lookback_days}d, long-short": (ret, to)}
    notes = ["today's mega caps only: the history is survivor-biased",
              "weekly rebalance on $1 long / $1 short means turnover, and the cost line, run high for this one"]
    try:
        st = data.ken_french("F-F_ST_Reversal_Factor_daily_CSV.zip").iloc[:, 0]
        j = pd.concat([ret.rename("strat"), st.rename("strev")], axis=1, join="inner").dropna()
        notes.append(f"correlation with Ken French ST_Rev factor over {len(j)} days: {j['strat'].corr(j['strev']):.2f}")
    except Exception as e:
        notes.append(f"Ken French ST_Rev comparison skipped ({e.__class__.__name__})")
    bt.show(res, notes)
    d = px.index[-1:]
    w = reversal_weights(px, d, args.lookback_days, args.skip_days, args.sector_neutral).iloc[0].dropna()
    pos = pd.DataFrame({"weight": w, f"past_{args.lookback_days}d_ret": px.pct_change(args.lookback_days).iloc[-1].reindex(w.index)})
    pos = pos.sort_values("weight")
    print(f"\npositions as of {d[0].date()} (top and bottom 8; negative = short)")
    print(pd.concat([pos.head(8), pos.tail(8)]).round(4).to_string())
    bt.save_positions(SLUG, pos)


if __name__ == "__main__":
    main()
