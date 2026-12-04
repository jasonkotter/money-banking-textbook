# Money, Banking, and the Macroeconomy

An open textbook for business students by Jason Kotter, written for ACC 453 (Money and
Banking). It is a working draft: chapters are still being revised, and some passages carry
yellow "Needs verification" flags that mark open items.

**Read the book:** https://jasonkotter.github.io/money-banking-textbook/

## What is here

| Path | What it is |
|---|---|
| `docs/` | the rendered book, served by GitHub Pages |
| `labs/` | the in-class Colab labs. Each chapter that has a lab links to it with an Open in Colab button; see `labs/README.md` |
| `chapters/`, `index.qmd`, `dashboard.qmd`, `_quarto.yml` | the Quarto source for the book's pages |
| `chapters/_figures/` | the code and markup behind each figure and table |
| `data_scripts/` | the scripts that download the FRED and FDIC data the charts use |
| `styles.scss`, `_tokens.scss`, `assets/`, `dashboard/`, `mb_theme.py` | the book's styling and the Economy Dashboard |

The Economy Dashboard (`dashboard.html`) is rebuilt every morning from fresh FRED data by
`.github/workflows/dashboard.yml`, which also deploys `docs/` to GitHub Pages. The chapters'
charts are refreshed with each new edition of the pages, about once a semester.

The downloaded data are not in this repository. The rendered pages in `docs/` already contain
every chart, and the labs pull live data from FRED and the FDIC each time they run. To
re-render the book yourself, run the scripts in `data_scripts/` first (they need a free FRED
API key in the `FRED_API_KEY` environment variable), then `quarto render` (the output goes to
`_book/`).

The chapter sources are generated from the author's drafts, which live elsewhere, so this
repository is a published copy rather than the place where the book is edited.

## Data sources

The charts use public data from FRED (Federal Reserve Bank of St. Louis), the FDIC's BankFind
Suite, and other sources named in each figure's source line. Some FRED series are copyrighted
by their providers (for example Coinbase, Moody's, ICE Data Indices, S&P Dow Jones Indices,
and Cboe); they are shown here for teaching, with attribution, and remain subject to their
providers' terms.
