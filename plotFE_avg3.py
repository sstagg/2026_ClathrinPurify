#!/usr/bin/env python3

import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm


def parse_new_uvvis_tsv(path: str) -> pd.DataFrame:
    """
    Parse the new NanoDrop-style TSV format:

    Structure (repeated blocks):
        c1
        timestamp
        Wavelength (nm)\t10mm Absorbance
        //metadata lines...
        190.0\t65.7
        190.5\t67.3
        ...

    Returns a tidy dataframe:
        columns = [sample, wavelength, absorption]
    """
    records = []

    with open(path, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    i = 0
    n = len(lines)

    while i < n:
        # First line of a block = sample name (e.g., c1, c2, blank1, etc.)
        sample_name = lines[i]
        i += 1

        if i >= n:
            break

        # Next line is timestamp (we don't strictly need it)
        timestamp = lines[i]
        i += 1

        # Expect header line: "Wavelength (nm)\t10mm Absorbance"
        if i < n and "Wavelength" in lines[i]:
            i += 1  # skip header

        # Skip metadata lines starting with //
        while i < n and lines[i].startswith("//"):
            i += 1

        # Now read numeric data until next non-numeric block
        while i < n:
            parts = lines[i].split("\t")

            # Valid data rows should have at least 2 numeric columns
            if len(parts) >= 2:
                try:
                    wl = float(parts[0])
                    abs_val = float(parts[1])
                    records.append(
                        {
                            "Sample Name": sample_name,
                            "Timestamp": timestamp,
                            "wavelength": wl,
                            "absorption": abs_val,
                        }
                    )
                    i += 1
                    continue
                except ValueError:
                    # Not numeric -> start of next block
                    break
            else:
                break

    df = pd.DataFrame(records)
    return df


def apply_filters(df, wl_min=None, wl_max=None, sample=None):
    if wl_min is not None:
        df = df[df["wavelength"] >= wl_min]
    if wl_max is not None:
        df = df[df["wavelength"] <= wl_max]
    if sample is not None:
        df = df[df["Sample Name"] == sample]
    return df


def average_by_sample_and_wavelength(df, err_mode="sem"):
    """
    Average replicates with the same sample name (e.g., c1, c2)
    """
    grouped = (
        df.groupby(["Sample Name", "wavelength"], as_index=False)
        .agg(
            mean=("absorption", "mean"),
            sd=("absorption", "std"),
            n=("absorption", "count"),
        )
    )

    grouped["sd"] = grouped["sd"].fillna(0.0)

    if err_mode == "sd":
        grouped["err"] = grouped["sd"]
    else:  # SEM (default)
        grouped["err"] = grouped["sd"] / np.sqrt(grouped["n"].clip(lower=1))

    return grouped


def plot_averaged(avg_df, title=None, every=1, out=None):
    """
    Plot ONLY averaged scans.
    Each sample gets its own unique color.
    """
    if avg_df.empty:
        raise ValueError("No data to plot after filtering/averaging.")

    plt.figure()

    sample_names = sorted(avg_df["Sample Name"].unique())

    # Assign one distinct color per sample
    cmap = cm.get_cmap("Paired", len(sample_names))  # good for many spectra
    sample_to_color = {name: cmap(i) for i, name in enumerate(sample_names)}

    for sample_name, g in avg_df.groupby("Sample Name", sort=True):
        g = g.sort_values("wavelength")

        if every > 1:
            g = g.iloc[::every]

        color = sample_to_color[sample_name]

        plt.errorbar(
            g["wavelength"],
            g["mean"],
            yerr=g["err"],
            label=sample_name,
            color=color,
            linewidth=1.5,
            elinewidth=0.8,
            capsize=1.5,
        )

    plt.xlabel("Wavelength (nm)")
    plt.ylabel("Absorbance (mean)")
    plt.title(title or "UV-Vis Averaged Spectra (Mean ± Error)")
    plt.legend(title="Sample")
    plt.tight_layout()

    if out:
        plt.savefig(out, bbox_inches="tight")
    else:
        plt.show()


def main():
    parser = argparse.ArgumentParser(
        description="Parse new-format NanoDrop TSV, average replicates, and plot with error bars."
    )
    parser.add_argument("tsv", help="Path to the TSV file")
    parser.add_argument("--wl-min", type=float, help="Minimum wavelength (nm)")
    parser.add_argument("--wl-max", type=float, help="Maximum wavelength (nm)")
    parser.add_argument("--sample", help="Plot only one sample name")
    parser.add_argument("--err", choices=["sem", "sd"], default="sem")
    parser.add_argument("--every", type=int, default=1, help="Plot every Nth point (for dense spectra)")
    parser.add_argument("--title", help="Custom plot title")
    parser.add_argument(
        "--out",
        help="Write plot to a file instead of opening an interactive window (for example: plot.pdf)",
    )

    args = parser.parse_args()

    df = parse_new_uvvis_tsv(args.tsv)
    df = apply_filters(df, args.wl_min, args.wl_max, args.sample)
    avg_df = average_by_sample_and_wavelength(df, err_mode=args.err)
    plot_averaged(avg_df, title=args.title, every=max(1, args.every), out=args.out)


if __name__ == "__main__":
    main()
