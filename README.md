# UV-Vis Averaging and Plotting

This directory contains NanoDrop UV-Vis exports and plotting scripts for averaging replicate spectra by sample name and plotting mean plus error bars.

The intended script for the full-spectrum NanoDrop export is `plotFE_avg3.py`.

## Input file

Use the TSV full-spectrum export:

- `UV-Vis 1_16_2026 3_51_31 PM.tsv`

Do not use the summary CSV export with `plotFE_avg3.py`. The CSV contains only selected wavelength columns, while `plotFE_avg3.py` expects the full wavelength-by-wavelength spectrum stored in the TSV block format.

## Python requirements

The script requires a Python environment with:

- `pandas`
- `numpy`
- `matplotlib`

## Usage

Recommended example:

```bash
python plotFE_avg3.py 'UV-Vis 1_16_2026 3_51_31 PM.tsv' --wl-max 250 --out plot.pdf
```

Show the interactive plot window:

```bash
python plotFE_avg3.py 'UV-Vis 1_16_2026 3_51_31 PM.tsv'
```

Another file-output example with a custom title and lighter point density:

```bash
python plotFE_avg3.py 'UV-Vis 1_16_2026 3_51_31 PM.tsv' --every 2 --title 'UV-Vis Averaged Spectra (Mean ± SEM)' --out averaged_plot.pdf
```

## Options

```text
--wl-min <float>   Minimum wavelength to include
--wl-max <float>   Maximum wavelength to include
--sample <name>    Plot only one sample name
--err sem|sd       Error bars as SEM or standard deviation
--every <int>      Plot every Nth wavelength point
--title <text>     Custom plot title
--out <path>       Write plot to a file instead of opening a window
```

## Notes

- Samples are grouped by `Sample Name`.
- Replicates with the same sample name are averaged at each wavelength.
- Error bars are SEM by default.
- If you are running headless or over a remote terminal, use `--out` to save a PDF or PNG instead of opening a display window.
