"""CryptoBench - my cryptography benchmarking project.

This program times how long different cryptography algorithms take:
  - key establishment (KEMs)
  - digital signatures
  - authenticated encryption (AEAD)

How to run it:
    python my_project.py results/run-1 "Usual machine"

It saves every timing into results/run-1/raw.csv, and the Python and library
versions into results/run-1/environment.txt. Then it reads raw.csv back in and
makes the tables (tables.md, summary.csv) and plots (kem.png, signature.png,
aead.png) for the report. The label at the end is optional and goes in their
titles.
"""

# Modules from Python's standard library
import csv
import math
import os
import platform
import statistics
import sys
import time

# The pyca/cryptography library, the same one used in the practicals
import cryptography
from cryptography.hazmat.backends.openssl.backend import backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import (
    ec,
    ed25519,
    mldsa,
    mlkem,
    padding,
    rsa,
    x25519,
)
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, AESGCMSIV, ChaCha20Poly1305

# ---- Settings from the project brief ----

# Each operation is run 101 times. Run 0 is a warm-up and is not used in the results.
RUNS = 101
# RSA key generation is very slow, so it only gets 21 runs.
RSA_KEYGEN_RUNS = 21
# The message sizes for authenticated encryption: 64 B, 1 KiB, 16 KiB and 1 MiB.
MESSAGE_LENGTHS = [64, 1024, 16384, 1048576]
# The column names on the first line of raw.csv.
CSV_HEADER = ["part", "algorithm", "operation", "message_bytes", "run", "nanoseconds"]


# ---- Timing ----

# Sourced from: Practical 5, Section 3 (timing code with time.perf_counter()).
# Changes made: uses perf_counter_ns() like the brief says, and runs the
# operation many times, saving each time in a list instead of printing it.
def time_runs(runs, operation, *arguments):
    timings = []
    for run in range(runs):
        # Start the timer, do the operation, stop the timer.
        before = time.perf_counter_ns()
        result = operation(*arguments)
        after = time.perf_counter_ns()
        # Delete the result after the timer has stopped, so that is not counted.
        del result
        # Save how many nanoseconds this run took.
        timings.append(after - before)
    return timings


# Sourced from: Practical 10, Appendix A (aes_gcm_encrypt_decrypt.py).
# Changes made: makes a new nonce for every run before the timer starts,
# because the brief says the nonce should not be timed. No associated data.
def time_encrypt_runs(runs, aead_cipher, plaintext_bytes):
    timings = []
    for run in range(runs):
        # A new random 12-byte nonce each time (a nonce must never be reused).
        nonce_bytes = os.urandom(12)
        # Time only the encryption.
        before = time.perf_counter_ns()
        ciphertext_bytes = aead_cipher.encrypt(nonce_bytes, plaintext_bytes, None)
        after = time.perf_counter_ns()
        del ciphertext_bytes
        timings.append(after - before)
    return timings


# My own code: saves the timings as rows for raw.csv and prints the results.
def record(rows, part, algorithm, operation, message_bytes, timings):
    # One row for every run, including the warm-up.
    for run, nanoseconds in enumerate(timings):
        rows.append((part, algorithm, operation, message_bytes, run, nanoseconds))

    # Work out the median and IQR without the warm-up (run 0), in milliseconds.
    measured = timings[1:]
    median_ms = statistics.median(measured) / 1_000_000
    q1, q2, q3 = statistics.quantiles(measured, n=4)
    iqr_ms = (q3 - q1) / 1_000_000

    # Print the result so I can see how far along the run is.
    label = operation if part != "aead" else operation + " " + str(message_bytes) + " B"
    print(f"    {label:<20} median {median_ms:12.4f} ms    IQR {iqr_ms:12.4f} ms", flush=True)


# ---- Key establishment (KEMs) ----
# Each KEM has an encapsulate function (Alice makes a secret and a ciphertext
# using Bob's public key) and a decapsulate function (Bob gets the same secret
# back using his private key), like in Practical 8, Appendix B.

# Sourced from: Practical 8, Appendix B. RSA-OAEP padding with SHA-256.
OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)


# Sourced from: Practical 8, Appendix A.
# Changes made: the key size is a parameter, so it works for 3072 and 7680 bits.
def rsa_keygen(key_size):
    return rsa.generate_private_key(public_exponent=65537, key_size=key_size)


# Sourced from: Practical 8, Appendix B (encapsulate and decapsulate).
# Changes made: renamed them, and left out the AES-GCM part of the example.
def rsa_oaep_encapsulate(public_key):
    # Make a random 32-byte secret and encrypt it with Bob's public key.
    secret = os.urandom(32)
    return secret, public_key.encrypt(secret, OAEP)


def rsa_oaep_decapsulate(private_key, encapsulation):
    # Bob decrypts the secret with his private key.
    return private_key.decrypt(encapsulation, OAEP)


# Sourced from: Practical 8, Section 3.1 (ECDH as a KEM).
# Changes made: put the steps into two functions that work for any curve.
def ecdh_encapsulate(public_key):
    # Alice makes a temporary key pair on the same curve as Bob's key.
    ephemeral = ec.generate_private_key(public_key.curve)
    # She combines it with Bob's public key to get the shared secret.
    secret = ephemeral.exchange(ec.ECDH(), public_key)
    # Her temporary public key is sent to Bob as the ciphertext.
    encapsulation = ephemeral.public_key().public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint,
    )
    return secret, encapsulation


def ecdh_decapsulate(private_key, encapsulation):
    # Bob turns the bytes back into Alice's public key...
    ephemeral = ec.EllipticCurvePublicKey.from_encoded_point(private_key.curve, encapsulation)
    # ...and combines it with his private key to get the same secret.
    return private_key.exchange(ec.ECDH(), ephemeral)


# Sourced from: Practical 11, Appendix B (hybrid_kem.py), only the X25519 part.
# Changes made: removed the ML-KEM and HKDF parts so X25519 is timed on its own.
def x25519_encapsulate(public_key):
    # Same idea as ECDH, but on Curve25519.
    ephemeral = x25519.X25519PrivateKey.generate()
    secret = ephemeral.exchange(public_key)
    # The public key is 32 raw bytes, which are sent as the ciphertext.
    encapsulation = ephemeral.public_key().public_bytes_raw()
    return secret, encapsulation


def x25519_decapsulate(private_key, encapsulation):
    # Bob loads Alice's public key and gets the same secret.
    ephemeral = x25519.X25519PublicKey.from_public_bytes(encapsulation)
    return private_key.exchange(ephemeral)


# Sourced from: Practical 11, Appendix A (ml_kem.py), Steps 2 and 3.
# ML-KEM has its own encapsulate and decapsulate methods, so these just call them.
def mlkem_encapsulate(public_key):
    return public_key.encapsulate()


def mlkem_decapsulate(private_key, ciphertext):
    return private_key.decapsulate(ciphertext)


# The KEM algorithms from Table 1 of the brief.
# Each line is: name, key generation function, its arguments, encapsulate, decapsulate.
# The key sizes and curves come from Practical 8, Table 1.
KEM_ALGORITHMS = [
    ("RSA-OAEP-3072", rsa_keygen, (3072,), rsa_oaep_encapsulate, rsa_oaep_decapsulate),
    ("RSA-OAEP-7680", rsa_keygen, (7680,), rsa_oaep_encapsulate, rsa_oaep_decapsulate),
    ("ECDH-P-256", ec.generate_private_key, (ec.SECP256R1(),), ecdh_encapsulate, ecdh_decapsulate),
    ("ECDH-P-384", ec.generate_private_key, (ec.SECP384R1(),), ecdh_encapsulate, ecdh_decapsulate),
    ("ECDH-P-521", ec.generate_private_key, (ec.SECP521R1(),), ecdh_encapsulate, ecdh_decapsulate),
    ("X25519", x25519.X25519PrivateKey.generate, (), x25519_encapsulate, x25519_decapsulate),
    ("ML-KEM-768", mlkem.MLKEM768PrivateKey.generate, (), mlkem_encapsulate, mlkem_decapsulate),
    ("ML-KEM-1024", mlkem.MLKEM1024PrivateKey.generate, (), mlkem_encapsulate, mlkem_decapsulate),
]


# Sourced from: Practical 11, Appendix A and Practical 6, Appendix A.
# Changes made: each step is timed 101 times (21 for RSA key generation), and
# an assert checks Alice and Bob get the same secret instead of printing them.
def benchmark_kem(rows, algorithm, keygen, keygen_arguments, encapsulate, decapsulate):
    # Set-up (not timed): make one key pair...
    private_key = keygen(*keygen_arguments)
    public_key = private_key.public_key()
    # ...and one ciphertext for decapsulate to use, and check that it works.
    secret, ciphertext = encapsulate(public_key)
    assert decapsulate(private_key, ciphertext) == secret

    # Time key generation (fewer runs for RSA because it is slow).
    keygen_runs = RSA_KEYGEN_RUNS if algorithm.startswith("RSA") else RUNS
    timings = time_runs(keygen_runs, keygen, *keygen_arguments)
    record(rows, "kem", algorithm, "keygen", 0, timings)

    # Time encapsulate.
    timings = time_runs(RUNS, encapsulate, public_key)
    record(rows, "kem", algorithm, "encapsulate", 0, timings)

    # Time decapsulate.
    timings = time_runs(RUNS, decapsulate, private_key, ciphertext)
    record(rows, "kem", algorithm, "decapsulate", 0, timings)


# ---- Digital signatures ----

# Sourced from: Practical 8, Appendix C (rsa_sign_verify.py). RSA-PSS padding with SHA-256.
PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH)

# The signature algorithms from Table 2 of the brief.
# Each line is: name, key generation function, its arguments, and the extra
# arguments that sign() and verify() need (like the padding and hash for RSA).
# Changes made: added P-384 with SHA-384 and P-521 with SHA-512 (Practical 8, Table 2).
SIGNATURE_ALGORITHMS = [
    ("RSA-PSS-3072", rsa_keygen, (3072,), (PSS, hashes.SHA256())),
    ("RSA-PSS-7680", rsa_keygen, (7680,), (PSS, hashes.SHA256())),
    ("ECDSA-P-256", ec.generate_private_key, (ec.SECP256R1(),), (ec.ECDSA(hashes.SHA256()),)),
    ("ECDSA-P-384", ec.generate_private_key, (ec.SECP384R1(),), (ec.ECDSA(hashes.SHA384()),)),
    ("ECDSA-P-521", ec.generate_private_key, (ec.SECP521R1(),), (ec.ECDSA(hashes.SHA512()),)),
    ("Ed25519", ed25519.Ed25519PrivateKey.generate, (), ()),
    ("ML-DSA-44", mldsa.MLDSA44PrivateKey.generate, (), ()),
    ("ML-DSA-65", mldsa.MLDSA65PrivateKey.generate, (), ()),
    ("ML-DSA-87", mldsa.MLDSA87PrivateKey.generate, (), ()),
]


# Sourced from: Practical 8, Appendices C and E and Practical 11, Appendix C.
# Changes made: each step is timed 101 times (21 for RSA key generation), and
# every algorithm signs the same 1 KiB message.
def benchmark_signature(rows, message, algorithm, keygen, keygen_arguments, extra_arguments):
    # Set-up (not timed): make one key pair and one signature, and check the
    # signature is valid (verify() gives an error if it is not).
    private_key = keygen(*keygen_arguments)
    public_key = private_key.public_key()
    signature = private_key.sign(message, *extra_arguments)
    public_key.verify(signature, message, *extra_arguments)

    # Time key generation (fewer runs for RSA because it is slow).
    keygen_runs = RSA_KEYGEN_RUNS if algorithm.startswith("RSA") else RUNS
    timings = time_runs(keygen_runs, keygen, *keygen_arguments)
    record(rows, "signature", algorithm, "keygen", 0, timings)

    # Time signing.
    timings = time_runs(RUNS, private_key.sign, message, *extra_arguments)
    record(rows, "signature", algorithm, "sign", 0, timings)

    # Time verifying.
    timings = time_runs(RUNS, public_key.verify, signature, message, *extra_arguments)
    record(rows, "signature", algorithm, "verify", 0, timings)


# ---- Authenticated encryption (AEAD) ----

# The AEAD algorithms from Table 3 of the brief.
# Each line is: name, cipher class, key length in bytes (16 = 128-bit, 32 = 256-bit).
AEAD_ALGORITHMS = [
    ("AES-128-GCM", AESGCM, 16),
    ("AES-256-GCM", AESGCM, 32),
    ("ChaCha20-Poly1305", ChaCha20Poly1305, 32),
    ("AES-256-GCM-SIV", AESGCMSIV, 32),
]


# Sourced from: Practical 10, Appendices A, B and C.
# Changes made: one function for all the ciphers because they work the same
# way, a random key and message from os.urandom(), no associated data, and an
# assert instead of prints.
def benchmark_aead(rows, algorithm, cipher_class, key_length, message_length):
    # Set-up (not timed): a random key, a random message and the cipher.
    key_bytes = os.urandom(key_length)
    plaintext_bytes = os.urandom(message_length)
    aead_cipher = cipher_class(key_bytes)
    # Make one ciphertext for decrypt to use, and check it decrypts correctly.
    nonce_bytes = os.urandom(12)
    ciphertext_bytes = aead_cipher.encrypt(nonce_bytes, plaintext_bytes, None)
    assert aead_cipher.decrypt(nonce_bytes, ciphertext_bytes, None) == plaintext_bytes

    # Time encryption (with a new nonce each run).
    timings = time_encrypt_runs(RUNS, aead_cipher, plaintext_bytes)
    record(rows, "aead", algorithm, "encrypt", message_length, timings)

    # Time decryption.
    timings = time_runs(RUNS, aead_cipher.decrypt, nonce_bytes, ciphertext_bytes, None)
    record(rows, "aead", algorithm, "decrypt", message_length, timings)


# ---- Tables for the report ----
# This part runs after the measuring is finished. It reads raw.csv back in, so
# every number in the tables comes straight from raw.csv.

# The operations in each part, in the same order as the tables in the brief.
OPERATIONS = {
    "kem": ["keygen", "encapsulate", "decapsulate"],
    "signature": ["keygen", "sign", "verify"],
    "aead": ["encrypt", "decrypt"],
}

# The title of each part, used in the tables and plots.
TITLES = {
    "kem": "Key establishment",
    "signature": "Digital signatures",
    "aead": "Authenticated encryption",
}


# Sourced from: Practical 2, Appendix A (repetition_finder.py), which opens a
# file with "with open" and groups values in a dictionary with setdefault().
# Changes made: reads a CSV file instead, groups the times by measurement, and
# skips run 0 (the warm-up).
def read_raw_csv(path):
    timings = {}
    with open(path, newline="", encoding="utf-8") as file:
        # Go through raw.csv one row at a time.
        for row in csv.DictReader(file):
            # Skip the warm-up run.
            if int(row["run"]) == 0:
                continue
            # Group the times by part, algorithm, operation and message size.
            key = (row["part"], row["algorithm"], row["operation"], int(row["message_bytes"]))
            timings.setdefault(key, []).append(int(row["nanoseconds"]))
    return timings


# My own code: works out the median, the quartiles and the IQR in
# milliseconds, the way the brief asks.
def summarise(nanoseconds):
    median = statistics.median(nanoseconds)
    q1, q2, q3 = statistics.quantiles(nanoseconds, n=4)
    return {
        "runs": len(nanoseconds),
        "median": median / 1_000_000,
        "q1": q1 / 1_000_000,
        "q3": q3 / 1_000_000,
        "iqr": (q3 - q1) / 1_000_000,
    }


# My own code: warns, if a measurement has the wrong number of runs.
def check_run_counts(summary):
    for (part, algorithm, operation, message_bytes), stats in summary.items():
        # There should be 100 runs after the warm-up (20 for RSA key generation).
        expected = 20 if operation == "keygen" and algorithm.startswith("RSA") else 100
        if stats["runs"] != expected:
            print(f"Warning: {part} {algorithm} {operation} {message_bytes} B has "
                  f"{stats['runs']} runs (after the warm-up), not {expected}.")


# My own code: rounds a time to three significant figures, e.g. 210, 1.90, 0.0403.
def three_significant_figures(value):
    if value == 0:
        return "0"
    rounded = float(f"{value:.3g}")
    # Work out how many decimal places are needed to show three figures.
    decimals = 2 - math.floor(math.log10(abs(rounded)))
    return f"{rounded:.{max(decimals, 0)}f}"


# My own code: lists the algorithms (and message sizes) of one part in the
# order they were measured, one for each row of the table.
def table_rows(part, summary):
    rows = []
    for key_part, algorithm, operation, message_bytes in summary:
        if key_part == part and (algorithm, message_bytes) not in rows:
            rows.append((algorithm, message_bytes))
    return rows


# My own code: builds one table in Markdown, laid out like Table 4 of the brief.
def markdown_table(part, summary, label):
    # The heading, and a line explaining what the numbers are.
    lines = [
        f"## {TITLES[part]} ({label})",
        "",
        "Times in milliseconds: the median and interquartile range (IQR) of 100 runs "
        "(20 for RSA keygen), leaving out the warm-up run.",
        "",
    ]
    # The column headings: a median and an IQR column for each operation.
    header = ["Algorithm"]
    if part == "aead":
        header.append("Message (B)")
    for operation in OPERATIONS[part]:
        header += [operation + " median", operation + " IQR"]
    lines.append("| " + " | ".join(header) + " |")
    # The line under the headings (the number columns are right-aligned).
    lines.append("|" + "|".join(["---"] + ["---:"] * (len(header) - 1)) + "|")

    # One row for each algorithm (and each message size for AEAD).
    for algorithm, message_bytes in table_rows(part, summary):
        cells = [algorithm]
        if part == "aead":
            cells.append(f"{message_bytes:,}")
        for operation in OPERATIONS[part]:
            stats = summary[(part, algorithm, operation, message_bytes)]
            cells += [three_significant_figures(stats["median"]),
                      three_significant_figures(stats["iqr"])]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


# My own code: saves the statistics, without rounding, to summary.csv.
def write_summary_csv(path, summary):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["part", "algorithm", "operation", "message_bytes", "runs",
                         "median_ms", "q1_ms", "q3_ms", "iqr_ms"])
        for (part, algorithm, operation, message_bytes), stats in summary.items():
            writer.writerow([part, algorithm, operation, message_bytes, stats["runs"],
                             f"{stats['median']:.6f}", f"{stats['q1']:.6f}",
                             f"{stats['q3']:.6f}", f"{stats['iqr']:.6f}"])


# ---- Plots for the report ----
# My own code: the practicals do not use matplotlib. matplotlib is only loaded
# inside these functions, after the timing is finished, so the measurements
# need nothing beyond pyca/cryptography and the standard library.

# The colours and marker shapes for the bars and lines in the plots.
SERIES_COLOURS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
MARKERS = ["o", "s", "^", "D"]
# The colours for the text, the grid lines and the axes.
TEXT_COLOUR = "#0b0b0b"
MUTED_COLOUR = "#52514e"
GRID_COLOUR = "#e1e0d9"
AXIS_COLOUR = "#c3c2b7"


# Makes a plot look cleaner: hides the top and right edges and adds light grid lines.
def style_axes(axes):
    for side in ["top", "right"]:
        axes.spines[side].set_visible(False)
    for side in ["left", "bottom"]:
        axes.spines[side].set_color(AXIS_COLOUR)
    axes.tick_params(colors=AXIS_COLOUR, labelcolor=TEXT_COLOUR, labelsize=9)
    axes.grid(axis="y", which="major", color=GRID_COLOUR, linewidth=0.8)
    axes.set_axisbelow(True)


# Finds the power of ten just below the smallest value and just above the
# largest, to use as the ends of a log scale.
def log_axis_limits(values):
    low = 10 ** math.floor(math.log10(min(values)))
    high = 10 ** math.ceil(math.log10(max(values)))
    return low, high


# Shows the numbers on an axis as normal numbers (0.01, 1, 1000) instead of
# powers of ten.
def plain_number(value, position):
    return f"{value:g}"


# Parts 2 and 3: a bar chart with a group of bars for each algorithm and a
# log scale for the time (like Figure 1 in the brief).
def plot_bars(part, summary, label, path):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    # The algorithms, operations and median times to plot.
    algorithms = [algorithm for algorithm, message_bytes in table_rows(part, summary)]
    operations = OPERATIONS[part]
    medians = {
        operation: [summary[(part, algorithm, operation, 0)]["median"] for algorithm in algorithms]
        for operation in operations
    }
    low, high = log_axis_limits([m for values in medians.values() for m in values])

    figure, axes = plt.subplots(figsize=(10, 4.8))
    # Each operation gets its own bar, side by side within each group.
    width = 0.8 / len(operations)
    for index, operation in enumerate(operations):
        offset = (index - (len(operations) - 1) / 2) * width
        positions = [group + offset for group in range(len(algorithms))]
        # A log scale has no zero, so each bar starts at the bottom of the axis.
        heights = [median - low for median in medians[operation]]
        axes.bar(positions, heights, width, bottom=low, label=operation,
                 color=SERIES_COLOURS[index], edgecolor="white", linewidth=1.2)

    # A log scale for the time, labelled with normal numbers.
    axes.set_yscale("log")
    axes.set_ylim(low, high)
    axes.yaxis.set_major_formatter(FuncFormatter(plain_number))
    axes.yaxis.set_minor_formatter(FuncFormatter(lambda value, position: ""))
    # The algorithm names along the bottom, tilted so long names do not overlap.
    axes.set_xticks(range(len(algorithms)))
    axes.set_xticklabels(algorithms, fontsize=8.5, rotation=25, ha="right",
                         rotation_mode="anchor")
    axes.set_xlim(-0.6, len(algorithms) - 0.4)
    # The axis labels, title and legend.
    axes.set_ylabel("Median time (ms, log scale)", color=TEXT_COLOUR)
    axes.set_xlabel("Algorithm", color=TEXT_COLOUR)
    style_axes(axes)
    axes.set_title(f"{TITLES[part]}: median time of each operation ({label})",
                   loc="left", color=TEXT_COLOUR, fontsize=11, pad=26)
    axes.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(operations),
                frameon=False, fontsize=9, handlelength=1.2, borderaxespad=0.2)

    # Save the plot as a PNG image.
    figure.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(figure)


# Moves labels apart if they are too close together, so they do not overlap.
def spread_labels(positions, gap):
    order = sorted(range(len(positions)), key=lambda i: positions[i])
    placed = list(positions)
    for previous, current in zip(order, order[1:]):
        if placed[current] - placed[previous] < gap:
            placed[current] = placed[previous] + gap
    return placed


# Part 4: a line graph of encryption time against message length, with log
# scales on both axes.
def plot_aead(summary, label, path):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

    # The algorithms, message lengths and median encryption times to plot.
    algorithms = []
    for algorithm, message_bytes in table_rows("aead", summary):
        if algorithm not in algorithms:
            algorithms.append(algorithm)
    lengths = sorted({message_bytes for algorithm, message_bytes in table_rows("aead", summary)})
    medians = {
        algorithm: [summary[("aead", algorithm, "encrypt", length)]["median"] for length in lengths]
        for algorithm in algorithms
    }
    low, high = log_axis_limits([m for values in medians.values() for m in values])

    figure, axes = plt.subplots(figsize=(8.5, 5))
    # One line for each algorithm, each with its own colour and marker shape.
    for index, algorithm in enumerate(algorithms):
        axes.plot(lengths, medians[algorithm], label=algorithm, color=SERIES_COLOURS[index],
                  marker=MARKERS[index], markersize=6, linewidth=1.6,
                  markeredgecolor="white", markeredgewidth=0.8)

    # Log scales on both axes, with a mark at each message length.
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set_ylim(low, high)
    axes.set_xlim(lengths[0] / 1.6, lengths[-1] * 1.6)
    axes.xaxis.set_major_locator(FixedLocator(lengths))
    axes.xaxis.set_minor_locator(NullLocator())
    axes.xaxis.set_major_formatter(FuncFormatter(lambda value, position: f"{value:,.0f}"))
    axes.yaxis.set_major_formatter(FuncFormatter(plain_number))
    axes.yaxis.set_minor_formatter(FuncFormatter(lambda value, position: ""))
    # The axis labels, grid, title and legend.
    axes.set_xlabel("Message length (bytes, log scale)", color=TEXT_COLOUR)
    axes.set_ylabel("Median encrypt time (ms, log scale)", color=TEXT_COLOUR)
    style_axes(axes)
    axes.grid(axis="x", which="major", color=GRID_COLOUR, linewidth=0.8)
    axes.set_title(f"{TITLES['aead']}: median encrypt time ({label})",
                   loc="left", color=TEXT_COLOUR, fontsize=11, pad=12)
    axes.legend(loc="upper left", frameon=False, fontsize=9)

    # Write each algorithm's name at the right-hand end of its line.
    to_axes = axes.transAxes.inverted()
    ends = [to_axes.transform(axes.transData.transform((lengths[-1], medians[a][-1])))
            for a in algorithms]
    heights = spread_labels([end[1] for end in ends], gap=0.055)
    for algorithm, end, height in zip(algorithms, ends, heights):
        axes.annotate(algorithm, xy=end, xycoords="axes fraction",
                      xytext=(1.03, height), textcoords="axes fraction",
                      va="center", fontsize=9, color=TEXT_COLOUR, annotation_clip=False,
                      arrowprops={"arrowstyle": "-", "color": MUTED_COLOUR,
                                  "linewidth": 0.6, "shrinkA": 0, "shrinkB": 3})

    # Save the plot as a PNG image.
    figure.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(figure)


# My own code: reads raw.csv back in and makes all the tables and plots.
def analyse(directory, label):
    # Read raw.csv and work out the statistics for every measurement.
    timings = read_raw_csv(os.path.join(directory, "raw.csv"))
    summary = {key: summarise(nanoseconds) for key, nanoseconds in timings.items()}
    check_run_counts(summary)

    # Save summary.csv.
    write_summary_csv(os.path.join(directory, "summary.csv"), summary)

    # Make the three tables, save them to tables.md and print them.
    tables = "\n".join(markdown_table(part, summary, label) for part in OPERATIONS)
    with open(os.path.join(directory, "tables.md"), "w", encoding="utf-8") as file:
        file.write(tables)
    print(tables)

    # Draw the three plots, but only if matplotlib is installed.
    try:
        import matplotlib
    except ImportError:
        print("matplotlib is not installed, so the plots were skipped.")
        print("Install it with: pip install -r requirements-analysis.txt")
        print("Then run the same command again to make the plots from raw.csv.")
        return
    # Save the plots straight to image files instead of opening a window.
    matplotlib.use("Agg")
    plot_bars("kem", summary, label, os.path.join(directory, "kem.png"))
    plot_bars("signature", summary, label, os.path.join(directory, "signature.png"))
    plot_aead(summary, label, os.path.join(directory, "aead.png"))
    print("Wrote tables.md, summary.csv, kem.png, signature.png and aead.png to " + directory)


# ---- Main program ----

# My own code: collects the versions and system details for Part 1 of the report.
def describe_environment():
    # Details about the timer, like how precise it is.
    clock = time.get_clock_info("perf_counter")
    lines = [
        "Python:             " + platform.python_version(),
        "pyca/cryptography:  " + cryptography.__version__,
        "OpenSSL:            " + backend.openssl_version_text(),
        "Operating system:   " + platform.platform(),
        "Architecture:       " + platform.machine(),
        "Processor:          " + platform.processor(),
        "Logical CPUs:       " + str(os.cpu_count()),
        "perf_counter_ns():  " + f"{clock.implementation}, resolution {clock.resolution * 1e9:g} ns",
    ]
    return "\n".join(lines)


# Sourced from: Practical 2, Appendix A (opening a file with "with open").
# Changes made: runs every benchmark, then writes all the timings to raw.csv
# with the csv module.
def measure(output_directory, raw_csv_path):
    # Make the folder if it does not exist yet.
    os.makedirs(output_directory, exist_ok=True)

    # Print the versions and start a timer for the whole run.
    environment = describe_environment()
    print(environment)
    print()
    print("Measuring; RSA-7680 key generation alone can take several minutes...")
    started = time.perf_counter()

    # Every timed run is saved here and written to raw.csv at the end.
    rows = []

    # Time all the KEMs.
    for algorithm, keygen, keygen_arguments, encapsulate, decapsulate in KEM_ALGORITHMS:
        print("[kem] " + algorithm, flush=True)
        benchmark_kem(rows, algorithm, keygen, keygen_arguments, encapsulate, decapsulate)

    # Make one random 1 KiB message and time all the signature algorithms on it.
    message = os.urandom(1024)
    for algorithm, keygen, keygen_arguments, extra_arguments in SIGNATURE_ALGORITHMS:
        print("[signature] " + algorithm, flush=True)
        benchmark_signature(rows, message, algorithm, keygen, keygen_arguments, extra_arguments)

    # Time all the AEAD ciphers at every message size.
    for algorithm, cipher_class, key_length in AEAD_ALGORITHMS:
        print("[aead] " + algorithm, flush=True)
        for message_length in MESSAGE_LENGTHS:
            benchmark_aead(rows, algorithm, cipher_class, key_length, message_length)

    # Write raw.csv only at the end, so a run that stops halfway leaves no
    # half-finished file. "\n" line endings keep it the same on Windows and Linux.
    with open(raw_csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)

    # Save the versions to environment.txt.
    with open(os.path.join(output_directory, "environment.txt"), "w", encoding="utf-8") as file:
        file.write(environment + "\n")

    # Print how long the whole run took.
    minutes = (time.perf_counter() - started) / 60
    print()
    print(f"Wrote {len(rows)} rows to {raw_csv_path} in {minutes:.1f} minutes.")


# Sourced from: Practical 3, Appendix A (checking sys.argv).
# Changes made: takes the folder to save into and an optional label for the
# tables and plots. A raw.csv that is already there is never measured over;
# the tables and plots are just made again from it.
def main():
    # Check the command line has a folder (and maybe a label).
    if len(sys.argv) not in (2, 3):
        print("Usage: python " + sys.argv[0] + ' <output directory> ["label for the tables and plots"]')
        print("For example: python " + sys.argv[0] + ' results/run-1 "Usual machine"')
        sys.exit(1)

    # Use the label if one was given, otherwise use the folder name.
    output_directory = sys.argv[1]
    if len(sys.argv) == 3:
        label = sys.argv[2]
    else:
        label = os.path.basename(os.path.normpath(output_directory))

    # Measure everything, unless raw.csv is already there (so a finished run
    # is never lost).
    raw_csv_path = os.path.join(output_directory, "raw.csv")
    if os.path.exists(raw_csv_path):
        print(raw_csv_path + " already exists, so nothing will be measured.")
        print("Making the tables and plots from it again instead.")
        print()
    else:
        measure(output_directory, raw_csv_path)
        print()

    # Make the tables and plots from raw.csv.
    analyse(output_directory, label)


# Run main() when this file is run as a program.
if __name__ == "__main__":
    main()
