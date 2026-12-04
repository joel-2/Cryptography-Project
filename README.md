# CryptoBench

A benchmark of classical and post-quantum cryptographic algorithms using
Python's `pyca/cryptography` package. It measures the running time of key
establishment, digital signatures and authenticated encryption, and reports
the median and interquartile range (IQR) of each operation.

## Algorithms

| Process | Algorithms | Operations |
|---|---|---|
| Key establishment | RSA-OAEP-3072, RSA-OAEP-7680, ECDH-P-256, ECDH-P-384, ECDH-P-521, X25519, ML-KEM-768, ML-KEM-1024 | keygen, encapsulate, decapsulate |
| Digital signatures | RSA-PSS-3072, RSA-PSS-7680, ECDSA-P-256, ECDSA-P-384, ECDSA-P-521, Ed25519, ML-DSA-44, ML-DSA-65, ML-DSA-87 | keygen, sign, verify |
| Authenticated encryption | AES-128-GCM, AES-256-GCM, ChaCha20-Poly1305, AES-256-GCM-SIV | encrypt, decrypt (64 B, 1 KiB, 16 KiB and 1 MiB messages) |

## Repository layout

| Path | Contents |
|---|---|
| `my_project.py` | The benchmark. Produces all of the data in one run, then builds the tables and plots from it. |
| `compare_runs.py` | Compares the two runs: median times side by side, with the ratio run 2 / run 1. |
| `requirements.txt` | The pinned `pyca/cryptography` version used for both runs. |
| `requirements-analysis.txt` | `matplotlib`, used only for the plots after measuring has finished. |
| `results/run-1/` | Run 1, on the usual machine. |
| `results/run-2/` | Run 2, in the second environment. |
| `results/comparison.md` | Output of `compare_runs.py`. |

Each run folder contains:

| File | Contents |
|---|---|
| `raw.csv` | Every timed run, warm-ups included |
| `environment.txt` | Python, `pyca/cryptography` and OpenSSL versions, and the timer resolution |
| `tables.md`, `summary.csv` | Median and IQR of every measurement, in milliseconds |
| `kem.png`, `signature.png`, `aead.png` | Plots of the median times |
| `hardware.txt` (run 1); `lscpu.txt`, `memory.txt`, `os.txt` (run 2) | Hardware and operating-system details |

## Environments

| | Run 1 | Run 2 |
|---|---|---|
| Machine | ASUS Zenbook 14 (UX3405MA) laptop | GitHub Codespaces virtual machine (Microsoft hypervisor) |
| CPU | Intel Core Ultra 7 155H (x86-64), 16 cores, 22 threads | Intel Xeon Platinum 8573C (x86-64), 2 vCPUs |
| Memory | 16 GB | 7.8 GiB |
| Operating system | Windows 11 Home (10.0.26300) | Ubuntu 24.04.5 LTS |
| Python | 3.11.9 | 3.11.9 |
| `pyca/cryptography` | 50.0.2 | 50.0.2 |
| OpenSSL | 4.0.3 | 4.0.3 |

## Set-up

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

## Usage

Close other programs before running. The commands used for the two runs were:

```
python my_project.py results/run-1 "My Machine"
python my_project.py results/run-2 "Codespaces Run"
```

The first argument is the output folder; the optional second argument is a
label for the table and plot titles. A run takes several minutes, most of it
RSA-7680 key generation.

The script never measures over an existing `raw.csv`. If the folder already
contains one, it rebuilds the tables and plots from it without measuring
again. If `matplotlib` is not installed, the plots are skipped.

To compare the two runs once both are complete:

```
python compare_runs.py
```

## Method

- Each operation is run 101 times in a single thread (21 times for RSA key
  generation), and each run is timed on its own with `time.perf_counter_ns()`.
- Run 0 is a warm-up: it is recorded in `raw.csv` but left out of the
  statistics.
- Keys, messages and inputs such as the ciphertext to decrypt are prepared
  outside the timing. Everything an operation does is timed, except the
  authenticated-encryption nonce, which is generated before the clock starts.
- The median comes from `statistics.median` and the IQR from
  `statistics.quantiles(n=4)` (Q3 - Q1). Times are reported in milliseconds to
  three significant figures.