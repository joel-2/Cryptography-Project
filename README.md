# CryptoBench

Measures the running times of classical and post-quantum key establishment,
digital signatures and authenticated encryption with Python's
`pyca/cryptography` package (version 50 or later).

## Repository layout

| File | What it is |
|---|---|
| `my_project.py` | The whole project. Measures everything in one run, writes `raw.csv` to the folder named on its command line, then makes the report's tables and plots from it. |
| `results/run-1/` | The run on my usual machine: `raw.csv`, `environment.txt`, `tables.md`, `summary.csv` and the plots. |
| `results/run-2/` | The same for the run in the second environment. |
| `requirements.txt` | The exact `pyca/cryptography` version, so both environments match. |
| `requirements-analysis.txt` | `matplotlib`, used only to draw the plots after the measuring is finished. |

## Set-up (as in Practical 2)

Windows:

```
python -m venv .venv
.venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt -r requirements-analysis.txt
```

Linux and macOS:

```
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt -r requirements-analysis.txt
```

Use the same Python version in both environments (`python --version`).

## Running it

Close other programs, keep a laptop on mains power (unless that is the point of
the second environment), and run:

```
python my_project.py results/run-1 "Usual machine"
```

In the second environment, run the same script, unchanged:

```
python my_project.py results/run-2 "Second environment"
```

The label at the end is optional; it goes in the titles of the tables and
plots. Each run takes several minutes, most of it RSA-7680 key generation, and
prints the median and IQR of every measurement as it goes.

When the measuring is finished, it writes:

- `raw.csv`: every timed run, warm-ups included
- `environment.txt`: the Python, `pyca/cryptography` and OpenSSL versions
- `tables.md` and `summary.csv`: the tables for the report
- `kem.png`, `signature.png` and `aead.png`: the plots for the report

It never measures over an existing `raw.csv`. If the folder already has one,
it just makes the tables and plots from it again. If `matplotlib` is not
installed, the plots are skipped; install it and run the same command again.

The statistics follow the brief: run 0 (the warm-up) is left out, the median is
`statistics.median`, and the IQR is Q3 - Q1 from `statistics.quantiles(n=4)`.
Times are given in milliseconds to three significant figures.
