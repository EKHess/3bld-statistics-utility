#!/usr/bin/env python3

import argparse
import numpy as np
import pandas as pd


def parse_time(value):
    """
    Parse solve values.

    Supported formats:
        43.21
        1:56.32
        DNF(19.16)
        DNF(1:56.32)

    Returns:
        float (total seconds) for successful solves
        np.nan for DNFs
    """

    if pd.isna(value):
        return np.nan

    s = str(value).strip().upper()

    # Handle DNF(...)
    if s.startswith("DNF"):
        return np.nan

    try:
        # Minute format
        if ":" in s:
            minutes, seconds = s.split(":")
            return int(minutes) * 60 + float(seconds)

        # Seconds-only format
        return float(s)

    except ValueError:
        return np.nan


def compute_round_average(times):
    """
    Compute blindfold average-of-5.

    Rules:
    - More than one DNF => DNF average
    - Remove best and worst solves
    - Worst solve may be a DNF
    - Average remaining 3 solves
    """

    dnf_count = np.isnan(times).sum()

    if dnf_count > 1:
        return np.nan

    # Exactly one DNF
    if dnf_count == 1:
        successful = times[~np.isnan(times)]

        best_idx = np.argmin(successful)
        remaining = np.delete(successful, best_idx)

        return remaining.mean()

    # No DNFs
    sorted_times = np.sort(times)

    middle_three = sorted_times[1:-1]

    return middle_three.mean()


def format_time(value):
    if np.isnan(value):
        return "DNF"

    return f"{value:.2f}"


def load_solves(csv_file):
    """
    Load solves from semicolon-delimited CSV.

    Assumes:
    - First row is header
    - One solve per row
    - Solve time is somewhere in the row

    Returns:
        DataFrame where each row is a round of 5 solves
    """

    raw_df = pd.read_csv(csv_file, sep=";")

    # Find the first column containing solve-like data
    solve_column = None

    for column in raw_df.columns:
        sample_values = raw_df[column].astype(str)

        if sample_values.str.contains(r"DNF|\d+\.\d+", regex=True).any():
            solve_column = column
            break

    if solve_column is None:
        raise ValueError("Could not locate solve-time column in CSV.")

    solves = raw_df[solve_column].apply(parse_time).to_list()

    # Number of complete rounds
    num_rounds = len(solves) // 5

    if num_rounds == 0:
        raise ValueError(
            "Insufficient number of rounds to compute solving statistics."
        )

    # Ignore incomplete trailing solves
    solves = solves[: num_rounds * 5]

    # Reshape into rounds of 5
    rounds = np.array(solves).reshape(num_rounds, 5)

    return pd.DataFrame(rounds)


def main():
    parser = argparse.ArgumentParser(
        description="Analyze blindfolded Rubik's Cube statistics."
    )

    parser.add_argument(
        "csv_file",
        nargs="?",
        default="stats.csv",
        help="CSV file to analyze (default: stats.csv)",
    )

    parser.add_argument(
        "--benchmark_low",
        nargs="?",
        default=20,
        type=int,
        help="Lower limit for solving time benchmark (default: 20)",
    )

    parser.add_argument(
        "--benchmark_high",
        nargs="?",
        default=45,
        type=int,
        help="Upper limit for solving time benchmark (default: 45)",
    )

    args = parser.parse_args()

    solve_df = load_solves(args.csv_file)

    num_rounds = len(solve_df)
    solves_per_round = solve_df.shape[1]

    # ------------------------------------------------------------
    # Global solve statistics
    # ------------------------------------------------------------

    total_solves = solve_df.size
    successful_solves = solve_df.notna().sum().sum()
    dnf_solves = solve_df.isna().sum().sum()

    solve_accuracy = (successful_solves / total_solves) * 100

    # ------------------------------------------------------------
    # Round accuracy
    # ------------------------------------------------------------

    successful_rounds = (solve_df.notna().sum(axis=1) >= 1).sum()

    round_accuracy = (successful_rounds / num_rounds) * 100

    # ------------------------------------------------------------
    # Benchmark probabilities
    # ------------------------------------------------------------

    benchmarks = range(args.benchmark_low, args.benchmark_high + 5, 5)

    successful_times = solve_df.stack().dropna()

    benchmark_results = {}

    for benchmark in benchmarks:
        below = (successful_times < benchmark).sum()

        probability = (below / successful_solves) * 100

        benchmark_results[benchmark] = probability

    # ------------------------------------------------------------
    # Average best solve
    # ------------------------------------------------------------

    best_solves = solve_df.min(axis=1, skipna=True)

    average_best_solve = best_solves.mean(skipna=True)

    # ------------------------------------------------------------
    # Round averages
    # ------------------------------------------------------------

    round_averages = []

    for _, row in solve_df.iterrows():
        avg = compute_round_average(row.to_numpy(dtype=float))
        round_averages.append(avg)

    round_averages = pd.Series(round_averages)

    # ------------------------------------------------------------
    # Round average accuracy
    # ------------------------------------------------------------

    valid_round_averages = round_averages.notna().sum()

    round_average_accuracy = (
        valid_round_averages / num_rounds
    ) * 100

    # ------------------------------------------------------------
    # Output
    # ------------------------------------------------------------

    print("=" * 60)
    print("BLINDFOLDED 3x3 STATISTICS")
    print("=" * 60)

    print("\nGENERAL")
    print("-" * 60)
    print(f"Total rounds:               {num_rounds}")
    print(f"Solves per round:           {solves_per_round}")
    print(f"Total solves:               {total_solves}")
    print(f"Successful solves:          {successful_solves}")
    print(f"DNFs:                       {dnf_solves}")

    print("\nACCURACY")
    print("-" * 60)
    print(f"Solve accuracy:             {solve_accuracy:.2f}%")
    print(f"Round accuracy:             {round_accuracy:.2f}%")
    print(f"Round average accuracy:     {round_average_accuracy:.2f}%")

    print("\nPROBABILITY BY BENCHMARK")
    print("-" * 60)

    for benchmark, probability in benchmark_results.items():
        print(
            f"Sub-{benchmark:>2} probability:        {probability:.2f}%"
        )

    print("\nBEST SOLVES")
    print("-" * 60)
    print(
        f"Average best solve:         {format_time(average_best_solve)}"
    )

    print("\nROUND AVERAGES")
    print("-" * 60)

    for idx, avg in enumerate(round_averages, start=1):
        print(f"Round {idx:>3}:               {format_time(avg)}")

    print("\nDONE")
    print("=" * 60)


if __name__ == "__main__":
    main()
