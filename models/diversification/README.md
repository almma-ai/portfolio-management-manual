# Diversification check (Chapter 3)

`diversification.py` shows what Markowitz (1952) means for a real list of holdings: the risk of a portfolio depends on how its holdings move together, not only on how much each one moves.

| Output | What it tells you |
| --- | --- |
| Correlation matrix | How alike each pair of holdings moves |
| Most and least alike pairs | Where the fund doubles a bet, and where it diversifies one |
| Portfolio volatility against the weighted average of the holdings' volatilities | The gap is what diversification buys |
| Share of variance from own variances and from covariance terms | As holdings are added, the covariance terms take over |
| Volatility without each holding | Which holding lowers the fund's risk and which raises it |

```
python3 diversification.py ../risk-dashboard/prices_sample.csv --exclude BENCH
python3 diversification.py prices.csv --exclude IWM --weights weights.csv
```

Without `--weights` the holdings are equally weighted. Dropping a holding re-weights the rest in proportion to their weights. The output is printed and written to `diversification.json`. The sample prices are hypothetical.

## Checked

For the sample file, the correlations, portfolio volatility, variance shares and drop-one volatilities were checked against an independent calculation in NumPy and agree.
