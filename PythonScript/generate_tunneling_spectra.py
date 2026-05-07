from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from cdw_plotting import (
    BLACK,
    BLUE,
    GREEN,
    ORANGE,
    dynes_dos,
    ensure_output_dir,
    kbt_mev,
    legend_kwargs,
    make_interpolator,
    normalize_minmax,
    plt,
    style_axes,
    thermal_convolution,
    thermal_width_mev,
    write_tsv,
)

PERIOD_INV_I = 0.00269
GAP_MEV = 165.0
GAMMA_REF_MEV = 0.30
EPS_REF_MEV = 10.0
CURRENTS_REF_UA = np.array([0.0, 10.0, 20.0, 50.0])
EPS_SENSITIVITY_MEV = np.array([5.0, 10.0, 20.0])
I_SENSITIVITY_UA = 20.0
I_MIN_OSC_UA = 10.0
I_MAX_OSC_UA = 50.0
DI_OSC_UA = 0.05
N_MAX_OSC = 80
TEMP_LOW_K = 1.55
TEMP_HIGH_K = 8.0
PERIOD_PRODUCT_EV = 4.797919602101209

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
OSC_CURRENT_GRID = np.arange(I_MIN_OSC_UA, I_MAX_OSC_UA + 1e-12, DI_OSC_UA)


def n_eff(eps_mev: float) -> float:
    return 1000.0 * PERIOD_PRODUCT_EV / eps_mev


def hbar_omega_mev(current_ua: float, eps_mev: float) -> float:
    return current_ua * eps_mev * PERIOD_INV_I


def time_averaged_dos(
    e_mev: np.ndarray,
    current_ua: float,
    eps_mev: float,
    delta_mev: float,
    gamma_mev: float,
) -> np.ndarray:
    omega = hbar_omega_mev(current_ua, eps_mev)
    return 0.5 * (
        dynes_dos(e_mev + omega / 2.0, delta_mev, gamma_mev)
        + dynes_dos(e_mev - omega / 2.0, delta_mev, gamma_mev)
    )


def conductance_curve(temp_k: float, current_ua: float, eps_mev: float, gamma_mev: float) -> np.ndarray:
    spec = time_averaged_dos(E_GRID, current_ua, eps_mev, GAP_MEV, gamma_mev)
    return thermal_convolution(E_GRID, spec, X_GRID, GAP_MEV, temp_k, DE_MEV)


def single_edge_oscillatory_profile(temp_k: float, gamma_mev: float):
    spec = dynes_dos(E_GRID, GAP_MEV, gamma_mev) - 1.0
    profile = thermal_convolution(E_GRID, spec, X_GRID, GAP_MEV, temp_k, DE_MEV)
    return make_interpolator(profile[:, 0], profile[:, 1], left=0.0, right=0.0)


def fixed_bias_response(current_ua: float, eps_mev: float, edge_profile) -> float:
    indices = np.arange(N_MAX_OSC + 1, dtype=float)
    detuning = eps_mev - (indices + 0.5) * hbar_omega_mev(current_ua, eps_mev)
    mask = (detuning >= X_MIN_MEV) & (detuning <= X_MAX_MEV)
    if not np.any(mask):
        return 0.0
    return float(np.sum(edge_profile(detuning[mask])))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the single-contact tunneling spectra figure and TSV data.")
    parser.add_argument("--outdir", default=".", help="Output directory for PDFs and TSV files.")
    args = parser.parse_args()

    outdir = ensure_output_dir(args.outdir)

    curve_data_low = {
        float(current): conductance_curve(TEMP_LOW_K, float(current), EPS_REF_MEV, GAMMA_REF_MEV)
        for current in CURRENTS_REF_UA
    }
    curve_data_high = {
        float(current): conductance_curve(TEMP_HIGH_K, float(current), EPS_REF_MEV, GAMMA_REF_MEV)
        for current in CURRENTS_REF_UA
    }
    curve_data_sensitivity = {
        float(eps): conductance_curve(TEMP_LOW_K, I_SENSITIVITY_UA, float(eps), GAMMA_REF_MEV)
        for eps in EPS_SENSITIVITY_MEV
    }

    edge_profile_low = single_edge_oscillatory_profile(TEMP_LOW_K, GAMMA_REF_MEV)
    edge_profile_high = single_edge_oscillatory_profile(TEMP_HIGH_K, GAMMA_REF_MEV)

    oscillation_raw_low = np.column_stack(
        [
            1.0 / OSC_CURRENT_GRID,
            [fixed_bias_response(float(current), EPS_REF_MEV, edge_profile_low) for current in OSC_CURRENT_GRID],
        ]
    )
    oscillation_raw_high = np.column_stack(
        [
            1.0 / OSC_CURRENT_GRID,
            [fixed_bias_response(float(current), EPS_REF_MEV, edge_profile_high) for current in OSC_CURRENT_GRID],
        ]
    )

    oscillation_data_low = normalize_minmax(oscillation_raw_low)
    oscillation_data_high = normalize_minmax(oscillation_raw_high)

    peak_indices = np.array(
        [
            n
            for n in range(N_MAX_OSC + 1)
            if I_MIN_OSC_UA <= 1.0 / (PERIOD_INV_I * (n + 0.5)) <= I_MAX_OSC_UA
        ],
        dtype=int,
    )
    peak_landau_data = np.column_stack([peak_indices, PERIOD_INV_I * (peak_indices + 0.5)])

    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.6), constrained_layout=True)

    current_colors = [BLACK, BLUE, GREEN, ORANGE]
    current_labels = [
        r"$I = 0$",
        r"$I = 10\,\mu\mathrm{A}$",
        r"$I = 20\,\mu\mathrm{A}$",
        r"$I = 50\,\mu\mathrm{A}$",
    ]
    for color, label, current in zip(current_colors, current_labels, CURRENTS_REF_UA, strict=True):
        axes[0].plot(curve_data_low[float(current)][:, 0], curve_data_low[float(current)][:, 1], color=color, lw=1.8, label=label)
        axes[1].plot(curve_data_high[float(current)][:, 0], curve_data_high[float(current)][:, 1], color=color, lw=1.8)

    sensitivity_colors = [BLUE, GREEN, ORANGE]
    sensitivity_labels = [
        r"$\epsilon = 5\,\mathrm{meV}$",
        r"$\epsilon = 10\,\mathrm{meV}$",
        r"$\epsilon = 20\,\mathrm{meV}$",
    ]
    for color, label, eps in zip(sensitivity_colors, sensitivity_labels, EPS_SENSITIVITY_MEV, strict=True):
        axes[2].plot(
            curve_data_sensitivity[float(eps)][:, 0],
            curve_data_sensitivity[float(eps)][:, 1],
            color=color,
            lw=1.8,
            label=label,
        )

    for ax in axes:
        style_axes(
            ax,
            xlabel=r"$eV - \Delta$ (meV)",
            ylabel=r"$(dI/dV)/G_{\mathrm{N}}$",
            hlines=[1.0],
        )

    axes[0].set_title(rf"(a) $T = 1.55\,\mathrm{{K}}$, $\epsilon = 10\,\mathrm{{meV}}$, $N_{{\mathrm{{eff}}}} \approx {round(n_eff(EPS_REF_MEV))}$")
    axes[1].set_title(r"(b) $T = 8\,\mathrm{K}$, $\epsilon = 10\,\mathrm{meV}$")
    axes[2].set_title(r"(c) $T = 1.55\,\mathrm{K}$, $I = 20\,\mu\mathrm{A}$")

    axes[0].legend(**legend_kwargs(loc="best"))
    axes[2].legend(**legend_kwargs(loc="best"))
    fig.savefig(outdir / "TunnelingSpectra.pdf")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4), constrained_layout=True)

    axes[0].plot(oscillation_data_low[:, 0], oscillation_data_low[:, 1], color=BLUE, lw=1.8, label=r"$T = 1.55\,\mathrm{K}$")
    axes[0].plot(oscillation_data_high[:, 0], oscillation_data_high[:, 1], color=ORANGE, lw=1.8, label=r"$T = 8\,\mathrm{K}$")
    style_axes(
        axes[0],
        xlabel=r"$1/I$ ($\mu\mathrm{A}^{-1}$)",
        ylabel="Normalized oscillatory contribution",
        xlim=(1.0 / I_MAX_OSC_UA, 1.0 / I_MIN_OSC_UA),
        ylim=(-0.02, 1.02),
        vlines=PERIOD_INV_I * (peak_indices + 0.5),
    )
    axes[0].set_title(r"(a) Sideband-resolved oscillatory part at $\epsilon = 10\,\mathrm{meV}$")
    axes[0].legend(**legend_kwargs(loc="best"))

    axes[1].plot(peak_landau_data[:, 0], peak_landau_data[:, 1], linestyle="none", marker="o", ms=4.5, color=BLACK)
    m_values = np.linspace(float(peak_indices.min()), float(peak_indices.max()), 200)
    axes[1].plot(m_values, PERIOD_INV_I * (m_values + 0.5), color=GREEN, lw=1.8)
    style_axes(
        axes[1],
        xlabel=r"$m$",
        ylabel=r"$1/I_m$ ($\mu\mathrm{A}^{-1}$)",
    )
    axes[1].set_title(r"(b) $1/I_m = \Delta(1/I)\,(m + 1/2)$")

    fig.savefig(outdir / "InverseCurrentOscillation.pdf")
    plt.close(fig)

    summary_rows = [
        ["period_Delta_1_over_I_microamp^-1", PERIOD_INV_I],
        ["gap_meV", GAP_MEV],
        ["gamma_reference_meV", GAMMA_REF_MEV],
        ["thermal_width_3.5kBT_at_1.55K_meV", thermal_width_mev(TEMP_LOW_K)],
        ["thermal_width_3.5kBT_at_8K_meV", thermal_width_mev(TEMP_HIGH_K)],
        ["epsilon_reference_meV", EPS_REF_MEV],
        ["N_eff_reference", n_eff(EPS_REF_MEV)],
        ["hbarOmega_reference_at_10uA_meV", hbar_omega_mev(10.0, EPS_REF_MEV)],
        ["hbarOmega_reference_at_20uA_meV", hbar_omega_mev(20.0, EPS_REF_MEV)],
        ["hbarOmega_reference_at_50uA_meV", hbar_omega_mev(50.0, EPS_REF_MEV)],
        ["oscillatory_profile_window_meV", X_MAX_MEV],
        ["N_eff_times_epsilon_eV", PERIOD_PRODUCT_EV],
    ]
    write_tsv(outdir / "TunnelingSpectraSummary.tsv", summary_rows)

    curve_rows: list[list[object]] = [["panel", "temperature_K", "current_uA", "epsilon_meV", "x_meV", "conductance_over_GN"]]
    for current in CURRENTS_REF_UA:
        for x_mev, conductance in curve_data_low[float(current)]:
            curve_rows.append(["lowT", TEMP_LOW_K, float(current), EPS_REF_MEV, x_mev, conductance])
    for current in CURRENTS_REF_UA:
        for x_mev, conductance in curve_data_high[float(current)]:
            curve_rows.append(["highT", TEMP_HIGH_K, float(current), EPS_REF_MEV, x_mev, conductance])
    for eps in EPS_SENSITIVITY_MEV:
        for x_mev, conductance in curve_data_sensitivity[float(eps)]:
            curve_rows.append(["sensitivity", TEMP_LOW_K, I_SENSITIVITY_UA, float(eps), x_mev, conductance])
    write_tsv(outdir / "TunnelingSpectraData.tsv", curve_rows)

    oscillation_rows: list[list[object]] = [
        ["panel", "temperature_K", "current_uA", "inverse_current_uA^-1", "response_raw", "response_normalized", "index"]
    ]
    for idx, current in enumerate(OSC_CURRENT_GRID):
        oscillation_rows.append(
            [
                "fixedBiasOscLowT",
                TEMP_LOW_K,
                float(current),
                oscillation_raw_low[idx, 0],
                oscillation_raw_low[idx, 1],
                oscillation_data_low[idx, 1],
                "",
            ]
        )
    for idx, current in enumerate(OSC_CURRENT_GRID):
        oscillation_rows.append(
            [
                "fixedBiasOscHighT",
                TEMP_HIGH_K,
                float(current),
                oscillation_raw_high[idx, 0],
                oscillation_raw_high[idx, 1],
                oscillation_data_high[idx, 1],
                "",
            ]
        )
    for n in peak_indices:
        oscillation_rows.append(
            [
                "peakPositions",
                TEMP_LOW_K,
                1.0 / (PERIOD_INV_I * (float(n) + 0.5)),
                PERIOD_INV_I * (float(n) + 0.5),
                "",
                "",
                int(n),
            ]
        )
    write_tsv(outdir / "InverseCurrentOscillationData.tsv", oscillation_rows)


if __name__ == "__main__":
    main()
