# Risk dashboard (Chapter 6)

`risk_dashboard.py` turns a CSV of prices into the return and risk measures of Chapter 6, for each holding and for the portfolio, against a benchmark.

| Measure | How it is computed |
| --- | --- |
| Arithmetic annual return | Mean period return × periods per year |
| Geometric annual return | Compound growth over the sample, annualized |
| Annual volatility | Sample standard deviation of period returns × √(periods per year) |
| Maximum drawdown | Largest fall from a running peak of wealth |
| Downside deviation | Root mean square of returns below the period risk-free rate, annualized |
| Sharpe ratio | (Arithmetic return − risk-free rate) ÷ volatility (Sharpe, 1966) |
| Beta | Covariance with the benchmark ÷ variance of the benchmark |
| Treynor ratio | (Arithmetic return − risk-free rate) ÷ beta (Treynor, 1965) |
| Jensen's alpha | Arithmetic return − [risk-free rate + beta × (benchmark return − risk-free rate)] (Jensen, 1968) |
| Tracking error | Standard deviation of return minus benchmark return, annualized |
| Information ratio | (Return − benchmark return) ÷ tracking error |

## Input

A CSV with a date in the first column, one column of prices per security and one for the benchmark. Use adjusted closes so dividends and splits are in the returns. Periods with a missing price in any column are dropped, and the script says how many.

`prices_sample.csv` is **hypothetical**: four made-up securities and a made-up benchmark over 252 trading days. It exists to test the script.

## Running it

```
python3 risk_dashboard.py prices_sample.csv --benchmark BENCH --rf 0.04
python3 risk_dashboard.py prices.csv --benchmark IWM --rf 0.04 --weights weights.csv
python3 risk_dashboard.py monthly.csv --benchmark IWM --periods 12
```

Without `--weights` the portfolio is equally weighted and rebalanced every period. `weights.csv` has the columns `ticker,weight`; weights are rescaled to sum to 1. The output is printed and written to `results.json`.

## Checked

The figures for the sample file were checked against an independent calculation in NumPy: arithmetic return, volatility, beta, maximum drawdown, Jensen's alpha and tracking error agree to the last printed digit.
