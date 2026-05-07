# CDW-Oscillation Calculation and Figure Pipelines

This directory contains the manuscript source, the current figure/data outputs, the original Wolfram Language scripts, and Python ports for the direct manuscript plotting pipelines.

## Main manuscript

- `main-prb-v9.tex`: current PRB draft source
- `main-prb-v9.pdf`: compiled manuscript

## Python scripts

These Python scripts are the current local Python workflow:

- `generate_tunneling_spectra.py`
  - Generates `TunnelingSpectra.pdf`
  - Generates `InverseCurrentOscillation.pdf`
  - Writes `TunnelingSpectraSummary.tsv`
  - Writes `TunnelingSpectraData.tsv`
  - Writes `InverseCurrentOscillationData.tsv`
  - Purpose: near-edge single-contact spectroscopy and fixed-bias `1/I` oscillation

- `generate_two_terminal_transport.py`
  - Generates `TwoTerminalTransport.pdf`
  - Writes `TwoTerminalTransportSummary.tsv`
  - Writes `TwoTerminalTransportData.tsv`
  - Purpose: homogeneous voltage-biased two-terminal reference calculation at fixed sliding frequency

- `generate_segmented_transport.py`
  - Generates `SegmentedTransport.pdf`
  - Writes `SegmentedTransportSummary.tsv`
  - Writes `SegmentedTransportData.tsv`
  - Purpose: current-biased segmented model for inner/outer terminal visibility

- `cdw_plotting.py`
  - Shared helper module for the Python scripts above
  - Handles plotting defaults, TSV export, Dynes DOS, thermal convolution, normalization, and polynomial detrending

## Original Wolfram scripts

These remain in the directory as the original source workflow:

- `generate_tunneling_spectra.wl`
- `generate_two_terminal_transport.wl`
- `generate_segmented_transport.wl`
- `check_cdw_math.wl`

## Python environment

Use the project-local virtual environment instead of system Python:

```bash
./.plotting-venv/bin/python --version
```

If the virtual environment does not exist yet:

```bash
python3 -m venv .plotting-venv
./.plotting-venv/bin/pip install -r requirements-python.txt
```

The current Python dependencies for the ported scripts are:

- `numpy`
- `matplotlib`

They are listed in `requirements-python.txt`.

## How to run the Python scripts

Run from this directory:

```bash
./.plotting-venv/bin/python generate_tunneling_spectra.py
./.plotting-venv/bin/python generate_two_terminal_transport.py
./.plotting-venv/bin/python generate_segmented_transport.py
```

Each script also accepts `--outdir` if you want the artifacts written somewhere else:

```bash
./.plotting-venv/bin/python generate_tunneling_spectra.py --outdir out/python-figures
./.plotting-venv/bin/python generate_segmented_transport.py --outdir out/python-figures
```

## How to rerun the original Wolfram workflow

If you want to reproduce the original non-Python workflow:

```bash
wolframscript -file generate_tunneling_spectra.wl
wolframscript -file generate_two_terminal_transport.wl
wolframscript -file generate_segmented_transport.wl
```

## Rebuild the manuscript

After refreshing the figure PDFs, rebuild the manuscript:

```bash
pdflatex main-prb-v9.tex
bibtex main-prb-v9
pdflatex main-prb-v9.tex
pdflatex main-prb-v9.tex
```

## Notes

- The Python ports for `generate_tunneling_spectra.py`, `generate_two_terminal_transport.py`, and `generate_segmented_transport.py` were numerically checked against the existing Wolfram-exported TSV outputs.
- The older Python files under `sliding_cdw_project/` are exploratory and are not part of the current manuscript figure pipeline.
