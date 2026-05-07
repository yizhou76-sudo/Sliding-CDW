from __future__ import annotations

import argparse

import numpy as np

from cdw_plotting import (
    BLUE,
    ORANGE,
    dynes_dos,
    ensure_output_dir,
    legend_kwargs,
    make_interpolator,
    plt,
    polynomial_residual,
    style_axes,
    thermal_convolution,
    thermal_width_mev,
    write_tsv,
)

PERIOD_INV_I = 0.00269
GAP_MEV = 165.0
GAMMA_REF_MEV = 0.30
EPS_REF_MEV = 10.0
TEMP_LOW_K = 1.55
TEMP_HIGH_K = 8.0

I_MIN_UA = 10.0
I_MAX_UA = 50.0
DI_UA = 0.05
N_MAX_OSC = 80

X_MIN_MEV = -4.0
X_MAX_MEV = 4.0
DX_MEV = 0.05
INTEGRATION_PAD_MEV = 20.0
DE_MEV = 0.02

X_GRID = np.arange(X_MIN_MEV, X_MAX_MEV + 1e-12, DX_MEV)
E_GRID = np.arange(
    GAP_MEV + X_MIN_MEV - INTEGRATION_PAD_MEV,
    GAP_MEV + X_MAX_MEV + INTEGRATION_PAD_MEV + 1e-12,
    DE_MEV,
)
CURRENT_GRID = np.arange(I_MIN_UA, I_MAX_UA + 1e-12, DI_UA)
INV_CURRENT_GRID = 1.0 / CURRENT_GRID


def hbar_omega_mev(current_ua: float, eps_mev: float) -> float:
    return current_ua * eps_mev * PERIOD_INV_I


def single_edge_oscillatory_profile(temp_k: float, gamma_mev: float):
    spec = dynes_dos(E_GRID, GAP_MEV, gamma_mev) - 1.0
    profile = thermal_convolution(E_GRID, spec, X_GRID, GAP_MEV, temp_k, DE_MEV)
    return make_interpolator(profile[:, 0], profile[:, 1], left=0.0, right=0.0)


def fixed_bias_response(current_ua: float, eps_mev: float, edge_profile) -> float:
    n_values = np.arange(N_MAX_OSC + 1, dtype=float)
    detuning = eps_mev - (n_values + 0.5) * hbar_omega_mev(current_ua, eps_mev)
    mask = (detuning >= X_MIN_MEV) & (detuning <= X_MAX_MEV)
    if not np.any(mask):
        return 0.0
    return float(np.sum(edge_profile(detuning[mask])))


def oscillation_residual_data(temp_k: float, gamma_mev: float) -> np.ndarray:
    edge_profile = single_edge_oscillatory_profile(temp_k, gamma_mev)
    raw_values = np.array([fixed_bias_response(float(current), EPS_REF_MEV, edge_profile) for current in CURRENT_GRID])
    residual, _, _ = polynomial_residual(INV_CURRENT_GRID, raw_values, degree=4, normalize="maxabs")
    return np.column_stack([INV_CURRENT_GRID, residual])


def turn_on(current_ua: np.ndarray | float) -> np.ndarray:
    current = np.asarray(current_ua, dtype=float)
    return 0.5 * (1.0 + np.tanh((current - 11.0) / 0.7))


def background_vab(current_ua: np.ndarray | float) -> np.ndarray:
    current = np.asarray(current_ua, dtype=float)
    return 16.0 + 0.22 * current + 0.0025 * (current - 24.0) ** 2


def background_vbc(current_ua: np.ndarray | float) -> np.ndarray:
    current = np.asarray(current_ua, dtype=float)
    return 2.5 + 0.030 * current + 0.0008 * (current - 24.0) ** 2


def inner_amplitude_mv(temp_k: float) -> float:
    return 0.90 if abs(temp_k - TEMP_LOW_K) < 1e-12 else 0.22


def outer_amplitude_mv(temp_k: float) -> float:
    return 0.0


def build_voltage_data(temp_k: float, kernel_interp) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    kernel = turn_on(CURRENT_GRID) * kernel_interp(INV_CURRENT_GRID)
    vab = background_vab(CURRENT_GRID) - outer_amplitude_mv(temp_k) * kernel
    vbc = background_vbc(CURRENT_GRID) - inner_amplitude_mv(temp_k) * kernel
    vcd = background_vab(CURRENT_GRID) - outer_amplitude_mv(temp_k) * kernel
    inner = np.column_stack([INV_CURRENT_GRID, vbc])
    outer_total = vab + vbc + vcd
    outer = np.column_stack([INV_CURRENT_GRID, outer_total])
    outer_residual = np.column_stack([INV_CURRENT_GRID, outer_total - (background_vab(CURRENT_GRID) + background_vbc(CURRENT_GRID) + background_vab(CURRENT_GRID))])
    return inner, outer, outer_residual


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the segmented transport figure and TSV data.")
    parser.add_argument("--outdir", default=".", help="Output directory for PDFs and TSV files.")
    args = parser.parse_args()

    outdir = ensure_output_dir(args.outdir)

    oscillation_low = oscillation_residual_data(TEMP_LOW_K, GAMMA_REF_MEV)
    oscillation_high = oscillation_residual_data(TEMP_HIGH_K, GAMMA_REF_MEV)
    interp_low = make_interpolator(oscillation_low[:, 0], oscillation_low[:, 1], left=0.0, right=0.0)
    interp_high = make_interpolator(oscillation_high[:, 0], oscillation_high[:, 1], left=0.0, right=0.0)

    inner_low, outer_low, outer_residual_low = build_voltage_data(TEMP_LOW_K, interp_low)
    inner_high, outer_high, outer_residual_high = build_voltage_data(TEMP_HIGH_K, interp_high)

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.2), constrained_layout=True)
    axes = axes.ravel()

    colors = [BLUE, ORANGE]
    labels = [r"$T = 1.55\,\mathrm{K}$", r"$T = 8\,\mathrm{K}$"]
    vlines = PERIOD_INV_I * (np.arange(7, 19) + 0.5)

    for ax, datasets, ylabel, title in [
        (axes[0], [inner_low, inner_high], r"$V_{2-3}^{1-4}$ (mV)", "(a) Inner-terminal voltage"),
        (axes[1], [outer_low, outer_high], r"$V_{1-4}^{1-4}$ (mV)", "(b) Outer-terminal voltage"),
        (axes[2], [outer_residual_low, outer_residual_high], r"Residual $\delta V_{1-4}^{1-4}$ (mV)", "(c) Outer-terminal oscillatory residual"),
        (axes[3], [oscillation_low, oscillation_high], "Normalized coherent oscillatory kernel", "(d) Coherent inner-segment kernel"),
    ]:
        for color, label, dataset in zip(colors, labels, datasets, strict=True):
            ax.plot(dataset[:, 0], dataset[:, 1], color=color, lw=1.8, label=label)
        style_axes(
            ax,
            xlabel=r"$1/I$ ($\mu\mathrm{A}^{-1}$)",
            ylabel=ylabel,
            xlim=(1.0 / I_MAX_UA, 1.0 / I_MIN_UA),
            vlines=vlines,
        )
        ax.set_title(title)

    axes[0].legend(**legend_kwargs((0.78, 0.80)))
    fig.savefig(outdir / "SegmentedTransport.pdf")
    plt.close(fig)

    summary_rows = [
        ["period_Delta_1_over_I_microamp^-1", PERIOD_INV_I],
        ["gap_meV", GAP_MEV],
        ["gamma_reference_meV", GAMMA_REF_MEV],
        ["thermal_width_3.5kBT_at_1.55K_meV", thermal_width_mev(TEMP_LOW_K)],
        ["thermal_width_3.5kBT_at_8K_meV", thermal_width_mev(TEMP_HIGH_K)],
        ["inner_segment_oscillation_amplitude_at_1.55K_mV", inner_amplitude_mv(TEMP_LOW_K)],
        ["inner_segment_oscillation_amplitude_at_8K_mV", inner_amplitude_mv(TEMP_HIGH_K)],
    ]
    write_tsv(outdir / "SegmentedTransportSummary.tsv", summary_rows)

    rows: list[list[object]] = [["panel", "temperature_K", "current_uA", "inverse_current_uA^-1", "value_mV_or_normalized"]]
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["inner", TEMP_LOW_K, float(current), inner_low[idx, 0], inner_low[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["inner", TEMP_HIGH_K, float(current), inner_high[idx, 0], inner_high[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["outer", TEMP_LOW_K, float(current), outer_low[idx, 0], outer_low[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["outer", TEMP_HIGH_K, float(current), outer_high[idx, 0], outer_high[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["outerResidual", TEMP_LOW_K, float(current), outer_residual_low[idx, 0], outer_residual_low[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["outerResidual", TEMP_HIGH_K, float(current), outer_residual_high[idx, 0], outer_residual_high[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["kernel", TEMP_LOW_K, float(current), oscillation_low[idx, 0], oscillation_low[idx, 1]])
    for idx, current in enumerate(CURRENT_GRID):
        rows.append(["kernel", TEMP_HIGH_K, float(current), oscillation_high[idx, 0], oscillation_high[idx, 1]])
    write_tsv(outdir / "SegmentedTransportData.tsv", rows)


if __name__ == "__main__":
    main()
