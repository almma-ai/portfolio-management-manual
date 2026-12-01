# The AI-Powered Portfolio Management Manual

*An AI-Enhanced Ethical Approach to Capital Allocation Under Uncertainty*

Companion repository for *The AI-Powered Portfolio Management Manual*, by Lucas E. Wall (Smart Data Track, forthcoming). The book is written for FIN451, Portfolio Management, at the Busch School of Business, The Catholic University of America, where students manage the Cardinal Fund. It is the third book in the series that began with *The AI-Powered Financial Statements Modeling Manual* ([repository](https://github.com/almma-ai/financial-modeling-manual)).

The book is in progress. This repository grows chapter by chapter; the table says what is here today.

## What is here

| Folder | Contents | Status |
| --- | --- | --- |
| `pdf/` | The free PDF of the book | Posted when the book is published |
| `prompts/` | Every prompt printed in the book, by chapter, with the book's IDs, ready to copy | Posted as each chapter is drafted |
| `readings/` | Full references for every paper the chapters are built on, with DOIs; no copies of the articles | Kept current |
| `models/diversification/` | The Chapter 3 script: correlation matrix, the share of risk from covariance, and the fund's volatility without each holding | Available |
| `models/risk-dashboard/` | The Chapter 6 script: return and risk measures for each holding and for the portfolio, from a CSV of prices | Available |
| `charters/` | The Chapter 1 example: a delegation charter for a price-download agent, written to the open [Delegation Charter specification](https://github.com/almma-ai/delegation-charter) | Available |
| `ERRATA.md` | Corrections to the printed book | Kept current |

Every calculation in the book runs on free data. Bloomberg screens appear only in an optional appendix.

## Running the risk dashboard

```
cd models/risk-dashboard
python3 risk_dashboard.py prices_sample.csv --benchmark BENCH --rf 0.04
```

It needs only the Python standard library. It prints the measures and writes `results.json`. The sample prices are hypothetical; replace them with your own export.

## Reporting an error

Open an issue with the page or table number, what the book says and what it should say. Confirmed corrections go into `ERRATA.md`.

## License

The author's text, tables, models and code in this repository are licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0); see `LICENSE.md`. Market data, filings and other material owned by others are not covered.

Nothing here is a recommendation to buy, sell or hold any security.
