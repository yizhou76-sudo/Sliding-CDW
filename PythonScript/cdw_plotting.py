from __future__ import annotations

import csv
import math
import os
from pathlib import Path
from typing import Callable, Iterable, Sequence

import numpy as np

_MPLCONFIGDIR = Path(__file__).resolve().parent / ".mplconfig"
_MPLCONFIGDIR.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPLCONFIGDIR))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

plt.rcParams.update(
    {
        "font.family": "DejaVu Serif",
        "mathtext.fontset": "dejavuserif",
        "axes.unicode_minus": False,
        "axes.labelsize": 11,
        "axes.titlesize": 11,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 10,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)

KB_MEV_PER_K = 8.617333262145e-2

BLACK = "#000000"
BLUE = "#3373B2"
GREEN = "#009E79"
ORANGE = "#D15A1A"
PURPLE = "#A63AB8"
RED = "#D1331E"
GRID = "0.84"
FRAME = "0.2"


def ensure_output_dir(path: str | os.PathLike[str]) -> Path:
    outdir = Path(path).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    return outdir


def kbt_mev(temp_k: float) -> float:
    return KB_MEV_PER_K * temp_k


def thermal_width_mev(temp_k: float) -> float:
    return 3.5 * kbt_mev(temp_k)


def sech2(values: np.ndarray) -> np.ndarray:
    return 1.0 / np.cosh(values) ** 2


def dynes_dos(e_mev: np.ndarray | float, delta_mev: float, gamma_mev: float) -> np.ndarray:
    z = np.asarray(e_mev, dtype=float) + 1j * gamma_mev
    return np.real(z / np.sqrt(z * z - delta_mev * delta_mev))


def thermal_convolution(
    e_grid: np.ndarray,
    spectrum: np.ndarray,
    x_grid: np.ndarray,
    center_mev: float,
    temp_k: float,
    d_e_mev: float,
) -> np.ndarray:
    thermal = kbt_mev(temp_k)
    shifted = center_mev + x_grid[:, None]
    arg = (e_grid[None, :] - shifted) / (2.0 * thermal)
    kernel = sech2(arg) / (4.0 * thermal)
    return np.column_stack([x_grid, d_e_mev * kernel @ spectrum])


def make_interpolator(
    x_values: Sequence[float],
    y_values: Sequence[float],
    *,
    left: float | None = None,
    right: float | None = None,
) -> Callable[[np.ndarray | float], np.ndarray]:
    x = np.asarray(x_values, dtype=float)
    y = np.asarray(y_values, dtype=float)
    order = np.argsort(x)
    x = x[order]
    y = y[order]
    left_value = y[0] if left is None else left
    right_value = y[-1] if right is None else right

    def interpolate(query: np.ndarray | float) -> np.ndarray:
        query_array = np.asarray(query, dtype=float)
        result = np.interp(query_array, x, y, left=left_value, right=right_value)
        return result

    return interpolate


def normalize_minmax(data: np.ndarray) -> np.ndarray:
    values = np.asarray(data[:, 1], dtype=float)
    minimum = float(values.min())
    maximum = float(values.max())
    if maximum <= minimum:
        scaled = np.zeros_like(values)
    else:
        scaled = (values - minimum) / (maximum - minimum)
    return np.column_stack([data[:, 0], scaled])


def polynomial_residual(
    x_values: Sequence[float],
    y_values: Sequence[float],
    degree: int = 4,
    *,
    normalize: str | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = np.asarray(x_values, dtype=float)
    y = np.asarray(y_values, dtype=float)
    coeffs = np.polyfit(x, y, degree)
    fit = np.polyval(coeffs, x)
    residual = y - fit
    if normalize == "maxabs":
        scale = float(np.max(np.abs(residual)))
        if scale > 0.0:
            residual = residual / scale
    elif normalize == "rms":
        scale = float(np.sqrt(np.mean(residual**2)))
        if scale > 0.0:
            residual = residual / scale
    return residual, fit, coeffs


def legend_kwargs(
    anchor: tuple[float, float] | None = None,
    *,
    loc: str = "center",
) -> dict[str, object]:
    kwargs: dict[str, object] = {
        "loc": loc,
        "frameon": True,
        "fancybox": True,
        "framealpha": 1.0,
        "facecolor": "white",
        "edgecolor": "0.4",
        "borderpad": 0.5,
        "labelspacing": 0.35,
    }
    if anchor is not None:
        kwargs["bbox_to_anchor"] = anchor
    return kwargs


def style_axes(
    ax: plt.Axes,
    *,
    xlabel: str,
    ylabel: str,
    xlim: tuple[float, float] | None = None,
    ylim: tuple[float, float] | None = None,
    vlines: Iterable[float] | None = None,
    hlines: Iterable[float] | None = None,
) -> None:
    for spine in ax.spines.values():
        spine.set_linewidth(1.1)
        spine.set_color(FRAME)
    ax.tick_params(direction="out", width=1.0, color=FRAME)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if xlim is not None:
        ax.set_xlim(*xlim)
    if ylim is not None:
        ax.set_ylim(*ylim)
    if vlines is not None:
        for value in vlines:
            ax.axvline(value, color=GRID, linestyle="--", linewidth=0.9, zorder=0)
    if hlines is not None:
        for value in hlines:
            ax.axhline(value, color=GRID, linestyle="--", linewidth=0.9, zorder=0)


def format_scalar(value: object) -> str:
    if value == "":
        return ""
    if isinstance(value, (np.integer, int)) and not isinstance(value, bool):
        return str(int(value))
    if isinstance(value, (np.floating, float)):
        number = float(value)
        if math.isfinite(number):
            return f"{number:.15g}"
        return str(number)
    return str(value)


def write_tsv(path: str | os.PathLike[str], rows: Sequence[Sequence[object]]) -> None:
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        for row in rows:
            writer.writerow([format_scalar(item) for item in row])
