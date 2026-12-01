"""Compares run 1 and run 2 for Part 6 of the report.

Usage: python compare_runs.py

Writes results/comparison.md with both medians and the ratio run 2 / run 1.
"""

# Same functions as my_project.py, so the medians match the report's tables.
from my_project import OPERATIONS, TITLES, read_raw_csv, summarise, three_significant_figures

RUN_1_CSV = "results/run-1/raw.csv"
RUN_2_CSV = "results/run-2/raw.csv"
OUTPUT_PATH = "results/comparison.md"

RUN_1_DESCRIPTION = "laptop, Intel Core Ultra 7 155H, Windows 11"
RUN_2_DESCRIPTION = "GitHub Codespaces, Intel Xeon Platinum 8573C, 2 vCPUs, Ubuntu 24.04"


def comparison_table(part, run_1, run_2):
    lines = [f"## {TITLES[part]}", ""]

    header = ["Algorithm"]
    if part == "aead":
        header.append("Message (B)")
    header += ["Operation", "Run 1 (laptop)", "Run 2 (Codespaces)", "Ratio"]
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "|".join(["---"] * (len(header) - 3) + ["---:"] * 3) + "|")

    for key in run_1:
        key_part, algorithm, operation, message_bytes = key
        if key_part != part:
            continue
        median_1 = run_1[key]["median"]
        median_2 = run_2[key]["median"]
        row = [algorithm]
        if part == "aead":
            row.append(f"{message_bytes:,}")
        # Ratio below 1 means run 2 was faster.
        row += [operation, three_significant_figures(median_1),
                three_significant_figures(median_2), f"{median_2 / median_1:.2f}"]
        lines.append("| " + " | ".join(row) + " |")

    lines.append("")
    return lines


def main():
    run_1 = {key: summarise(times) for key, times in read_raw_csv(RUN_1_CSV).items()}
    run_2 = {key: summarise(times) for key, times in read_raw_csv(RUN_2_CSV).items()}

    if set(run_1) != set(run_2):
        print("The two runs do not have the same measurements, so they cannot be compared.")
        return

    lines = [
        "# Run 1 vs run 2",
        "",
        f"Median times in milliseconds, computed from {RUN_1_CSV} ({RUN_1_DESCRIPTION}) "
        f"and {RUN_2_CSV} ({RUN_2_DESCRIPTION}). "
        "Ratio = run 2 / run 1: below 1 means faster in Codespaces, above 1 means slower.",
        "",
    ]
    for part in OPERATIONS:
        lines += comparison_table(part, run_1, run_2)

    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as file:
        file.write("\n".join(lines))
    print(f"Compared {len(run_1)} measurements and wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
