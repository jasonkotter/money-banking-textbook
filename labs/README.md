# In-class Colab labs (task A.4)

Six notebooks: an ungraded warm-up for video 00.1 and five in-class labs graded for
participation. They climb the Python ladder in task A.5. Each lab stands on its own: it pulls
live data (FRED's CSV link, the FDIC BankFind API, and in Lab 4 the FRED API with the student's
own key), draws plain matplotlib charts, and ends with a question answered from that day's
numbers. Nothing reads the book's cached data. If FRED is down, the lab moves to another day.

| Notebook | Chapter | Proposed day | Python step (A.5) | Data | Closing question |
|---|---|---|---|---|---|
| `lab00-colab-warmup` | 1 | before Tue Jan 12 (video 00.1) | run a cell, change a number | Maddison world GDP per person, typed in | how many times richer than in 1820 (ungraded) |
| `lab01-pulling-fred-data` | 2 | Thu Jan 14 | `pd.read_csv` from FRED; a `fred()` function | `M2SL`, `M1SL`, `M2V`, `CPIAUCSL`, `GDPC1` | how M2 growth since 2020 beyond inflation split between velocity and real output |
| `lab02-inflation-and-growth-rates` | 2–3 | Tue Jan 19 | `asfreq`, `pct_change`, annualizing, recession shading | `CPIAUCSL`, `PCEPI`, `PCEPILFE`, `GDPC1`, `USREC`, `M2SL` | is inflation above 2% and moving toward it or away |
| `lab03-bank-balance-sheets` | 5 | Tue Feb 2, after the Spring 2020 case | combining series; matching units (H.8 billions, H.4.1 millions) | `TOTCI`, `TOTLL`, `DPSACBW027SBOG`, `WSHOSHO` | which source of deposits dominated in 2020–21 and since 2023 |
| `lab04-bankfind-and-fred-apis` | 7 | Thu Feb 18 (also the notebook video 07.6 walks through) | APIs and JSON; BankFind (no key), then the FRED API (key in Colab Secrets) | BankFind `financials`; FRED `CORALACBS` | Bank of Utah's ROE against its peer median; today's charge-off rate |
| `lab05-fed-balance-sheet` | 11 | Thu Mar 18, after "Is the Fed broke?" | stacked charts; lining up daily and weekly data | `TREAST`, `WSHOMCB`, `WALCL`, `WLFN`, `WRBWFRBL`, `WLRRAOL`, `WDTGAL`, `IORB`, `RESPPLLOPNWW` | is the deferred asset growing or shrinking, and what that says about the Fed's earnings |

The days are proposals and are not yet in `classroom/schedule.md`. Ch. 8 (bond pricing) and
Ch. 10 (spreads) are on the A.5 ladder but have no lab, because those class days are full.
Labs 3 and 5 reveal the answers to their day's case, so run them after the case.

Each lab runs about 25 minutes. None has been timed with students.

## Files

- `src/labNN-*.py`: the sources. Edit these, not the notebooks. Each is plain Python in
  "percent" format: `# %%` starts a code cell, `# %% [markdown]` starts a text cell whose lines
  begin with `# `. A source file also runs as an ordinary script.
- `labNN-*.ipynb`: the notebooks students open, built from the sources, with no outputs.
- `build.py`: builds the notebooks, and with `--test` runs each one top to bottom against live
  data.

```powershell
& "$env:LOCALAPPDATA\miniconda3\envs\mb-book\python.exe" site\labs\build.py
& "$env:LOCALAPPDATA\miniconda3\envs\mb-book\python.exe" site\labs\build.py --test
& "$env:LOCALAPPDATA\miniconda3\envs\mb-book\python.exe" site\labs\build.py --test lab04
```

`--test` runs in a temporary folder, prints each cell's text output, and stops at the first
error. For Lab 4 it stands in for Colab's Secrets panel by reading `FRED_API_KEY` from the
environment, as the site's data scripts do. "Your turn" cells are commented out, so `--test`
does not run them.

## Publishing

The labs are served from the book's public repository,
https://github.com/jasonkotter/money-banking-textbook, in its `labs/` folder. Colab opens a
notebook straight from there, at
`https://colab.research.google.com/github/jasonkotter/money-banking-textbook/blob/main/labs/<lab>.ipynb`.
The book renders only the pages in `_quarto.yml`, so the notebooks here do not become book pages.

`COLAB_LABS` in `tools/md_to_qmd.py` holds that folder's address, and `LABS` in the same file
maps each chapter to its labs: Ch. 1, 2, 3, 5, 7, and 11, one button per lab, labeled with the
lab's title. After changing a lab, rebuild the notebooks with `build.py` and publish with
`tools/publish_public.py`; students who open the button get the new copy. A student's own
saved copy in Google Drive does not change.

## Conventions

- Self-contained: every lab defines its own `fred()` (Appendix A, Section 5) and imports only
  pandas, matplotlib, and requests, which Colab already has.
- Plain matplotlib, matching Appendix A, Section 6 and videos 00.3 and 07.6. No book styling.
- Every chart has a title, units on the vertical axis, and a source line.
- Text cells are written to the student. Their dates and numbers describe history, not
  the current reading, so they should go stale slowly; recheck them each semester (Lab 3, Part 3
  describes the deposit chart through 2026). Current values come only from code output.
- No class dates inside the notebooks, so they carry over to the next semester.
