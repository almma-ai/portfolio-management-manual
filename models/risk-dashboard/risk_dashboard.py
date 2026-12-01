#!/usr/bin/env python3
"""Return and risk dashboard (Chapter 6, The AI-Powered Portfolio Management Manual).

Reads a CSV of prices (first column a date, one column per security, one
column for the benchmark), computes period returns and reports, for each
security and for the portfolio:

  arithmetic and geometric (compound) annual return, annual volatility,
  maximum drawdown, downside deviation, Sharpe ratio, beta, Treynor ratio,
  Jensen's alpha, tracking error and information ratio.

Standard library only. Usage:

  python3 risk_dashboard.py prices.csv --benchmark IWM --rf 0.04
  python3 risk_dashboard.py prices.csv --benchmark IWM --weights weights.csv

weights.csv has two columns, ticker and weight; weights are rescaled to sum
to 1. Without it the portfolio is equally weighted and rebalanced every
period. Results are printed and written to results.json.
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
    dates = [r[0] for r in body]
    series = {}
    for j, name in enumerate(header[1:], start=1):
        values = []
        for r in body:
            cell = r[j].strip() if j < len(r) else ""
            values.append(float(cell) if cell else None)
        series[name.strip()] = values
    return dates, series


def returns(prices):
    out = []
    for prev, cur in zip(prices, prices[1:]):
        if prev is None or cur is None or prev == 0:
            out.append(None)
        else:
            out.append(cur / prev - 1.0)
    return out


def complete_rows(columns):
    """Keep only periods where every column has a return."""
    keep = [i for i in range(len(columns[0])) if all(c[i] is not None for c in columns)]
    return keep


def max_drawdown(rets):
    wealth, peak, worst = 1.0, 1.0, 0.0
    for r in rets:
        wealth *= 1.0 + r
        peak = max(peak, wealth)
        worst = min(worst, wealth / peak - 1.0)
    return worst


def measures(rets, bench, rf, periods):
    n = len(rets)
    mean = statistics.fmean(rets)
    arith = mean * periods
    growth = math.prod(1.0 + r for r in rets)
    geo = growth ** (periods / n) - 1.0
    vol = statistics.stdev(rets) * math.sqrt(periods)
    rf_p = rf / periods
    downside = math.sqrt(sum(min(r - rf_p, 0.0) ** 2 for r in rets) / n) * math.sqrt(periods)
    sharpe = (arith - rf) / vol if vol else None
    bmean = statistics.fmean(bench)
    cov = sum((a - mean) * (b - bmean) for a, b in zip(rets, bench)) / (n - 1)
    bvar = statistics.variance(bench)
    beta = cov / bvar if bvar else None
    bench_arith = bmean * periods
    treynor = (arith - rf) / beta if beta else None
    jensen = arith - (rf + beta * (bench_arith - rf)) if beta is not None else None
    active = [a - b for a, b in zip(rets, bench)]
    te = statistics.stdev(active) * math.sqrt(periods)
    info = (arith - bench_arith) / te if te else None
    return {
        "periods": n,
        "arithmetic_annual_return": arith,
        "geometric_annual_return": geo,
        "annual_volatility": vol,
        "max_drawdown": max_drawdown(rets),
        "downside_deviation": downside,
        "sharpe": sharpe,
        "beta": beta,
        "treynor": treynor,
        "jensen_alpha": jensen,
        "tracking_error": te,
        "information_ratio": info,
    }


def read_weights(path, tickers):
    weights = {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if len(row) < 2 or row[0].strip().lower() == "ticker":
                continue
            weights[row[0].strip()] = float(row[1])
    missing = [t for t in weights if t not in tickers]
    if missing:
        sys.exit(f"Weights name tickers not in the price file: {', '.join(missing)}")
    total = sum(weights.values())
    return {t: w / total for t, w in weights.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prices")
    p.add_argument("--benchmark", required=True, help="column name of the benchmark")
    p.add_argument("--rf", type=float, default=0.0, help="annual risk-free rate, e.g. 0.04")
    p.add_argument("--periods", type=int, default=252, help="periods per year: 252 daily, 52 weekly, 12 monthly")
    p.add_argument("--weights", help="CSV of ticker,weight")
    p.add_argument("--out", default="results.json")
    a = p.parse_args()

    dates, prices = read_prices(a.prices)
    if a.benchmark not in prices:
        sys.exit(f"Benchmark column {a.benchmark!r} not found. Columns: {', '.join(prices)}")
    tickers = [t for t in prices if t != a.benchmark]
    weights = read_weights(a.weights, tickers) if a.weights else {t: 1.0 / len(tickers) for t in tickers}
    held = list(weights)

    rets = {t: returns(prices[t]) for t in held + [a.benchmark]}
    keep = complete_rows([rets[t] for t in held + [a.benchmark]])
    dropped = len(rets[a.benchmark]) - len(keep)
    rets = {t: [r[i] for i in keep] for t, r in rets.items()}
    if len(keep) < 3:
        sys.exit("Fewer than three complete periods; nothing to compute.")

    bench = rets[a.benchmark]
    port = [sum(weights[t] * rets[t][i] for t in held) for i in range(len(keep))]

    results = {
        "source_file": a.prices,
        "first_date": dates[keep[0]],
        "last_date": dates[keep[-1] + 1],
        "periods_per_year": a.periods,
        "risk_free_rate": a.rf,
        "benchmark": a.benchmark,
        "periods_dropped_for_missing_prices": dropped,
        "weights": weights,
        "portfolio": measures(port, bench, a.rf, a.periods),
        "benchmark_measures": measures(bench, bench, a.rf, a.periods),
        "securities": {t: measures(rets[t], bench, a.rf, a.periods) for t in held},
    }

    cols = ["arithmetic_annual_return", "geometric_annual_return", "annual_volatility",
            "max_drawdown", "sharpe", "beta", "jensen_alpha", "tracking_error"]
    short = ["Arith", "Geo", "Vol", "MaxDD", "Sharpe", "Beta", "Alpha", "TE"]
    print(f"{results['first_date']} to {results['last_date']}, {len(keep)} periods, "
          f"benchmark {a.benchmark}, rf {a.rf:.2%}")
    if dropped:
        print(f"Dropped {dropped} periods with a missing price.")
    print(f"{'':10}" + "".join(f"{s:>9}" for s in short))
    rows = [("Portfolio", results["portfolio"]), (a.benchmark, results["benchmark_measures"])]
    rows += [(t, results["securities"][t]) for t in held]
    for name, m in rows:
        line = f"{name:10}"
        for c in cols:
            v = m[c]
            line += f"{'n/a':>9}" if v is None else (f"{v:9.2f}" if c in ("sharpe", "beta") else f"{v:9.2%}")
        print(line)

    with open(a.out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
