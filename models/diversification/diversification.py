#!/usr/bin/env python3
"""Diversification check (Chapter 3, The AI-Powered Portfolio Management Manual).

From a CSV of prices (date column, one column per holding, optionally a
benchmark column to ignore), reports:

  1. the correlation matrix of period returns;
  2. the most and least correlated pairs;
  3. portfolio volatility, and how much of the portfolio's variance comes from
     the holdings' own variances and how much from the covariance terms;
  4. what happens to volatility when each holding is dropped and the rest are
     re-weighted.

Standard library only. Usage:

  python3 diversification.py prices.csv --exclude IWM
  python3 diversification.py prices.csv --exclude IWM --weights weights.csv

Without --weights the portfolio is equally weighted. Output is printed and
written to diversification.json.
"""

import argparse
import csv
import json
import math
import statistics
import sys


def read_prices(path):
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], [r for r in rows[1:] if r and r[0].strip()]
    out = {}
    for j, name in enumerate(header[1:], start=1):
        out[name.strip()] = [float(r[j]) if j < len(r) and r[j].strip() else None for r in body]
    return [r[0] for r in body], out


def returns(p):
    return [None if a is None or b is None or a == 0 else b / a - 1.0 for a, b in zip(p, p[1:])]


def cov(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)


def port_variance(names, w, C):
    return sum(w[i] * w[j] * C[a][b] for i, a in enumerate(names) for j, b in enumerate(names))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prices")
    p.add_argument("--exclude", nargs="*", default=[], help="columns to leave out, such as the benchmark")
    p.add_argument("--weights", help="CSV of ticker,weight")
    p.add_argument("--periods", type=int, default=252, help="periods per year: 252 daily, 52 weekly, 12 monthly")
    p.add_argument("--out", default="diversification.json")
    a = p.parse_args()

    dates, prices = read_prices(a.prices)
    names = [n for n in prices if n not in a.exclude]
    if a.weights:
        w = {}
        with open(a.weights, newline="") as f:
            for row in csv.reader(f):
                if len(row) >= 2 and row[0].strip().lower() != "ticker":
                    w[row[0].strip()] = float(row[1])
        names = [n for n in names if n in w]
        missing = [t for t in w if t not in prices]
        if missing:
            sys.exit(f"Weights name tickers not in the price file: {', '.join(missing)}")
    else:
        w = {n: 1.0 for n in names}
    total = sum(w[n] for n in names)
    w = {n: w[n] / total for n in names}
    if len(names) < 2:
        sys.exit("Need at least two holdings.")

    rets = {n: returns(prices[n]) for n in names}
    keep = [i for i in range(len(rets[names[0]])) if all(rets[n][i] is not None for n in names)]
    rets = {n: [rets[n][i] for i in keep] for n in names}
    C = {x: {y: cov(rets[x], rets[y]) * a.periods for y in names} for x in names}
    sd = {n: math.sqrt(C[n][n]) for n in names}
    R = {x: {y: C[x][y] / (sd[x] * sd[y]) for y in names} for x in names}

    pairs = sorted(((R[x][y], x, y) for i, x in enumerate(names) for y in names[i + 1:]), reverse=True)
    wl = [w[n] for n in names]
    var = port_variance(names, wl, C)
    own = sum(w[n] ** 2 * C[n][n] for n in names)
    vol = math.sqrt(var)
    weighted_avg_vol = sum(w[n] * sd[n] for n in names)

    drops = {}
    for d in names:
        rest = [n for n in names if n != d]
        s = sum(w[n] for n in rest)
        drops[d] = math.sqrt(port_variance(rest, [w[n] / s for n in rest], C))

    print(f"{len(keep)} periods, {len(names)} holdings")
    print("\nCorrelation matrix")
    print(f"{'':8}" + "".join(f"{n:>8}" for n in names))
    for x in names:
        print(f"{x:8}" + "".join(f"{R[x][y]:8.2f}" for y in names))
    print(f"\nMost alike:   {pairs[0][1]} and {pairs[0][2]}, correlation {pairs[0][0]:.2f}")
    print(f"Least alike:  {pairs[-1][1]} and {pairs[-1][2]}, correlation {pairs[-1][0]:.2f}")
    print(f"\nPortfolio volatility {vol:.2%}; weighted average of the holdings' volatilities {weighted_avg_vol:.2%}")
    print(f"Share of portfolio variance from the holdings' own variances: {own / var:.1%}; "
          f"from covariance terms: {1 - own / var:.1%}")
    print("\nVolatility if one holding is dropped (the rest re-weighted in proportion)")
    for d in sorted(names, key=lambda n: drops[n]):
        print(f"  without {d:8} {drops[d]:.2%}  ({drops[d] - vol:+.2%})")

    with open(a.out, "w") as f:
        json.dump({
            "source_file": a.prices, "periods": len(keep), "periods_per_year": a.periods,
            "weights": w, "correlation": R, "annual_volatility": sd,
            "portfolio_volatility": vol, "weighted_average_volatility": weighted_avg_vol,
            "variance_share_own": own / var, "variance_share_covariance": 1 - own / var,
            "volatility_without": drops,
        }, f, indent=2)
    print(f"\nWrote {a.out}")


if __name__ == "__main__":
    main()
