from __future__ import annotations

import argparse

import numpy as np

from cdw_plotting import (
    BLACK,
    BLUE,
    GREEN,
    ORANGE,
    PURPLE,
    dynes_dos,
    ensure_output_dir,
    legend_kwargs,
    make_interpolator,
    plt,
    style_axes,
    thermal_convolution,
    thermal_width_mev,
    write_tsv,
)

GAP_MEV = 165.0
GAMMA_REF_MEV = 0.30
OMEGAS_REF_MEV = np.array([0.0, 0.269, 0.538, 1.345])
OMEGA_MAX_PLOT_MEV = 1.5
TEMP_LOW_K = 1.55
TEMP_HIGH_K = 8.0
M_MAX_THRESHOLD = 4
M_MAX_VISIBLE = 10
X_NORM_MEV = 2.0

X_MIN_MEV = -6.0
X_MAX_MEV = 4.0
DX_MEV = 0.05

EDGE_X_MIN_MEV = -4.0
EDGE_X_MAX_MEV = 9.0
EDGE_DX_MEV = 0.05
INTEGRATION_PAD_MEV = 20.0
DE_MEV = 0.02

X_GRID = np.arange(X_MIN_MEV, X_MAX_MEV + 1e-12, DX_MEV)
EDGE_GRID = np.arange(EDGE_X_MIN_MEV, EDGE_X_MAX_MEV + 1e-12, EDGE_DX_MEV)
E_GRID = np.arange(
    GAP_MEV + EDGE_X_MIN_MEV - INTEGRATION_PAD_MEV,
    GAP_MEV + EDGE_X_MAX_MEV + INTEGRATION_PAD_MEV + 1e-12,
    DE_MEV,
)


def single_positive_edge_profile(temp_k: float, gamma_mev: float):
    spec = dynes_dos(E_GRID, GAP_MEV, gamma_mev)
    profile = thermal_convolution(E_GRID, spec, EDGE_GRID, GAP_MEV, temp_k, DE_MEV)
    return make_interpolator(profile[:, 0], profile[:, 1], left=0.0, right=1.0)


def visible_threshold_indices(omega_mev: float) -> np.ndarray:
    if omega_mev <= 0.0:
        return np.array([0], dtype=int)
    indices = [
        m
        for m in range(M_MAX_VISIBLE + 1)
        if X_MIN_MEV <= -(2.0 * m + 1.0) * omega_mev <= X_MAX_MEV + 2.0
    ]
    return np.array(indices if indices else [0], dtype=int)


def two_terminal_conductance_curve(temp_k: float, omega_mev: float, gamma_mev: float) -> np.ndarray:
    edge_profile = single_positive_edge_profile(temp_k, gamma_mev)
    indices = visible_threshold_indices(omega_mev).astype(float)
    detuning = X_GRID[:, None] / 2.0 + (indices[None, :] + 0.5) * omega_mev
    edge_values = edge_profile(detuning)
    return np.column_stack([X_GRID, np.sum(edge_values, axis=1)])


def normalize_by_reference_x(data: np.ndarray, x_ref_mev: float) -> np.ndarray:
    ref = float(np.interp(x_ref_mev, data[:, 0], data[:, 1]))
    normalized = np.zeros_like(data[:, 1]) if ref <= 0.0 else data[:, 1] / ref
    return np.column_stack([data[:, 0], normalized])


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the two-terminal transport reference figure and TSV data.")
    parser.add_argument("--outdir", default=".", help="Output directory for PDFs and TSV files.")
    args = parser.parse_args()

    outdir = ensure_output_dir(args.outdir)

    curve_data_low_raw = {
        float(omega): two_terminal_conductance_curve(TEMP_LOW_K, float(omega), GAMMA_REF_MEV)
        for omega in OMEGAS_REF_MEV
    }
    curve_data_high_raw = {
        float(omega): two_terminal_conductance_curve(TEMP_HIGH_K, float(omega), GAMMA_REF_MEV)
        for omega in OMEGAS_REF_MEV
    }
    curve_data_low = {
        float(omega): normalize_by_reference_x(curve_data_low_raw[float(omega)], X_NORM_MEV)
        for omega in OMEGAS_REF_MEV
    }
    curve_data_high = {
        float(omega): normalize_by_reference_x(curve_data_high_raw[float(omega)], X_NORM_MEV)
        for omega in OMEGAS_REF_MEV
    }

    omega_grid = np.arange(0.0, OMEGA_MAX_PLOT_MEV + 1e-12, 0.02)
    threshold_families = [
        np.column_stack([omega_grid, -(2.0 * m + 1.0) * omega_grid]) for m in range(M_MAX_THRESHOLD + 1)
    ]

    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.6), constrained_layout=True)

    omega_colors = [BLACK, BLUE, GREEN, ORANGE]
    omega_labels = [
        r"$\hbar\Omega = 0$",
        r"$\hbar\Omega = 0.269\,\mathrm{meV}$",
        r"$\hbar\Omega = 0.538\,\mathrm{meV}$",
        r"$\hbar\Omega = 1.345\,\mathrm{meV}$",
    ]

    for color, label, omega in zip(omega_colors, omega_labels, OMEGAS_REF_MEV, strict=True):
        axes[0].plot(curve_data_low[float(omega)][:, 0], curve_data_low[float(omega)][:, 1], color=color, lw=1.8, label=label)
        axes[1].plot(curve_data_high[float(omega)][:, 0], curve_data_high[float(omega)][:, 1], color=color, lw=1.8)

    for ax in axes[:2]:
        style_axes(
            ax,
            xlabel=r"$eV - 2\Delta$ (meV)",
            ylabel=r"Normalized $(dI/dV)$",
            xlim=(X_MIN_MEV, X_MAX_MEV),
            ylim=(0.0, 1.65),
            hlines=[1.0],
        )

    axes[0].set_title(r"(a) $T = 1.55\,\mathrm{K}$")
    axes[1].set_title(r"(b) $T = 8\,\mathrm{K}$")
    handles, labels = axes[0].get_legend_handles_labels()

    threshold_colors = [BLACK, BLUE, GREEN, ORANGE, PURPLE]
    for color, family, m in zip(threshold_colors, threshold_families, range(M_MAX_THRESHOLD + 1), strict=True):
        axes[2].plot(family[:, 0], family[:, 1], color=color, lw=1.8, label=rf"$m = {m}$")
    style_axes(
        axes[2],
        xlabel=r"$\hbar\Omega$ (meV)",
        ylabel=r"$eV_m - 2\Delta$ (meV)",
        xlim=(0.0, OMEGA_MAX_PLOT_MEV),
        ylim=(X_MIN_MEV, 0.1),
        vlines=[0.0],
        hlines=[0.0],
    )
    axes[2].set_title(r"(c) Threshold sequence")
    axes[2].legend(**legend_kwargs((0.78, 0.74)))

    fig.legend(
        handles,
        labels,
        loc="outside lower center",
        ncol=4,
        frameon=True,
        fancybox=True,
        framealpha=1.0,
        facecolor="white",
        edgecolor="0.4",
        borderpad=0.45,
        columnspacing=1.1,
        handlelength=2.0,
    )

    fig.savefig(outdir / "TwoTerminalTransport.pdf")
    plt.close(fig)

    summary_rows = [
        ["gap_meV", GAP_MEV],
        ["gamma_reference_meV", GAMMA_REF_MEV],
        ["thermal_width_3.5kBT_at_1.55K_meV", thermal_width_mev(TEMP_LOW_K)],
        ["thermal_width_3.5kBT_at_8K_meV", thermal_width_mev(TEMP_HIGH_K)],
        ["x_reference_for_normalization_meV", X_NORM_MEV],
        ["omega_reference_1_meV", OMEGAS_REF_MEV[0]],
        ["omega_reference_2_meV", OMEGAS_REF_MEV[1]],
        ["omega_reference_3_meV", OMEGAS_REF_MEV[2]],
        ["omega_reference_4_meV", OMEGAS_REF_MEV[3]],
    ]
    write_tsv(outdir / "TwoTerminalTransportSummary.tsv", summary_rows)

    rows: list[list[object]] = [
        ["panel", "temperature_K", "hbarOmega_meV", "eV_minus_2Delta_meV", "conductance_raw", "conductance_normalized", "index"]
    ]
    for omega in OMEGAS_REF_MEV:
        raw = curve_data_low_raw[float(omega)]
        normalized = curve_data_low[float(omega)]
        for idx, (x_val, raw_val) in enumerate(raw):
            rows.append(["lowT", TEMP_LOW_K, float(omega), x_val, raw_val, normalized[idx, 1], ""])
    for omega in OMEGAS_REF_MEV:
        raw = curve_data_high_raw[float(omega)]
        normalized = curve_data_high[float(omega)]
        for idx, (x_val, raw_val) in enumerate(raw):
            rows.append(["highT", TEMP_HIGH_K, float(omega), x_val, raw_val, normalized[idx, 1], ""])
    threshold_export_grid = np.arange(0.0, OMEGA_MAX_PLOT_MEV + 1e-12, 0.05)
    for m in range(M_MAX_THRESHOLD + 1):
        for omega in threshold_export_grid:
            rows.append(["thresholds", TEMP_LOW_K, omega, -(2.0 * m + 1.0) * omega, "", "", m])
    write_tsv(outdir / "TwoTerminalTransportData.tsv", rows)


if __name__ == "__main__":
    main()
