# Sliding-CDW

## 🧑‍💻 User

Here is a theoretical paper. Please go through it and let's discuss the structure, framing, and physics in details.

---
## 🤖 Assistant

This is a beautifully written, tightly argued theoretical paper. As a fellow theoretical physicist, I really appreciate the narrative arc of this manuscript. The author tackles a specific, striking experimental anomaly—the $1/I$ (inverse-current) oscillations observed in the quasi-1D sliding CDW insulator $(\text{TaSe}_4)_2\text{I}$—and builds a comprehensive phenomenological framework to explain it. 

Let's break down the paper into three main categories for our discussion: **Structure & Framing**, **The Core Physics**, and **Theoretical Critiques/Open Questions**.

---

### 1. Structure and Framing
The paper is masterfully structured. The author employs a "stepping-stone" pedagogical approach, which is ideal for a *Physical Review B* (PRB) audience. Instead of jumping straight to a heavy, black-box non-equilibrium Green’s function (NEGF) numerical simulation, the author builds intuition layer by layer:
1.  **The Isolated System:** Exact analytical solution of the sliding CDW (Floquet states).
2.  **Weak Single-Probe Spectroscopy:** Demonstrates how the $1/I$ periodicity naturally emerges from the Floquet sidebands when cut along a fixed voltage bias.
3.  **Homogeneous Two-Terminal Transport:** Shows how the sidebands appear as threshold shifts in a standard Landauer setup.
4.  **Segmented Multi-Terminal Transport:** A phenomenological circuit model explaining the spatial *visibility* of the oscillations (why inner probes see it, but raw outer probes don't).
5.  **Microscopic NEGF Validation:** A toy-model numerical check using Büttiker dephasing probes to validate the segmented model.

**Framing strength:** The author explicitly identifies the sliding CDW as an *intrinsic dc-to-ac converter*. Framing this as an "internal Floquet" system (as opposed to the usual external laser/microwave-driven Floquet systems) is conceptually elegant and immediately hooks the reader. 

### 2. The Core Physics Details

#### A. The Intrinsic Floquet Mechanism
The starting point is the mean-field 1D CDW Hamiltonian. When the CDW slides, the phase $\phi(t) = \phi_0 - \Omega t$. Because $\Omega = \pi j_{\text{CDW}}/e$, the condensate's steady DC motion acts as a temporal AC drive on the quasiparticles. 
*   **The Exact Solution:** The author maps the $2\times2$ time-dependent Hamiltonian $H_{\mathbf{k}}$ to a Floquet Hamiltonian $H_{\mathbf{k}}^F$. The math here is standard but clean. 
*   **The Physical Consequence:** The static square-root DOS singularities at the gap edges $\pm \Delta$ split into a ladder of Floquet sidebands. Specifically, the fundamental gap edge splits by $\pm \hbar\Omega/2$, and harmonics appear at integer multiples of $\hbar\Omega$. 

#### B. The Origin of the $1/I$ Oscillation
This is the theoretical centerpiece of the paper. How do we get $1/I$? 
*   In a weak tunneling setup, the probe current derivative $dI/dV$ is proportional to the local density of states.
*   The Floquet sideband singularities occur at energies $E_m = E_v + (m + 1/2)\hbar\Omega$.
*   If you hold the bias voltage $\epsilon = eV - E_v$ fixed, a resonance occurs every time a sideband crosses the probe chemical potential.
*   Therefore, resonance requires $\epsilon = (m + 1/2)\hbar\Omega$. 
*   Since $\Omega \propto I$, we get $(m+1/2) \propto 1/I$. **The fixed-bias crossing of a linear-in-current Floquet ladder yields a $1/I$ periodicity.** It's a gorgeous, simple derivation.

*Side note on theoretical rigor:* I highly respect that the author explicitly handles the basis transformation (Appendix J) between the diagonal Floquet basis of the isolated CDW and the *physical electron basis* required to couple to stationary metallic leads. Many papers gloss over this subtlety.

#### C. Transport, Dephasing, and "Visibility"
The experiment by Le *et al.* used multiple terminals and showed that the $1/I$ oscillations were highly visible on the inner voltage probes but masked on the outer terminals. 
*   **The segmented model:** The author simply assumes the coherent Floquet physics is localized to the center of the sample, while the outer segments are just classical series resistors (smooth background). 
*   **The NEGF check:** To prove this isn't just a mathematical trick, they build a 6-site Floquet-Büttiker chain. By adding "dephasing probes" (wide-band limit leads that inject/extract phase-randomized electrons without net charge current) to the outer sites, they successfully recreate the experimental visibility hierarchy. 

### 3. Critiques, Gaps, and Points for Discussion
If I were refereeing this paper, I would recommend it for publication, but I would want to discuss a few physical "swept-under-the-rug" aspects:

**1. The "Effective Channel Number" ($N_{\text{eff}}$) is a massive phenomenological patch.**
To make the math match the experimental period $\Delta(1/I) = 0.00269 \mu\text{A}^{-1}$, the author finds that the effective number of 1D chains participating in the coherent tunneling is $N_{\text{eff}} \sim 480$. However, based on the physical cross-section of the nanowire, the geometric number of chains is $N_{\text{geom}} \sim 30,000$. 
*   *The Physics Question:* Why is the active transport channel 100 times smaller than the wire? Is the sliding CDW filamentary? Is it confined to the surface? The author admits this is a discrepancy, but explaining *why* $N_{\text{eff}} \ll N_{\text{geom}}$ requires physics beyond this model (likely involving pinning landscapes or domain walls).

**2. Lack of Self-Consistency (The "PRB-scale" admission).**
The author acknowledges this in the conclusion: they treat the sliding frequency $\Omega$ and the current $I$ as a simple linear constraint, and the voltage bias as an independent variable. In reality, $I$, $V$, and $\Omega$ must be solved self-consistently. The onset of sliding (depinning) is highly non-linear. The paper entirely bypasses the complex phase-slip dynamics at the contacts where the sliding condensate converts back to normal electrons.

**3. Single-band vs. Multi-band.**
The paper uses a single-band, two-branch ($+k_F, -k_F$) approximation. In real materials like $(\text{TaSe}_4)_2\text{I}$, there are often multiple bands crossing the Fermi level, some of which may not participate in the CDW. How would parallel normal conduction channels affect the visibility of the sidebands? The dephasing model captures this effectively, but not microscopically.

### How would you like to proceed?
We can dive deeper into the math of the Floquet mapping (Eqs. 6-11), critique the Büttiker dephasing probe implementation in the NEGF (Appendix I), or brainstorm how one might construct a fully self-consistent theory to fix the $N_{\text{eff}}$ problem!

---
## 🧑‍💻 User

Let begin with this issue: 2. Lack of Self-Consistency (The "PRB-scale" admission).

---
## 🤖 Assistant

This is the perfect place to start, because it cuts right to the heart of how idealized this model is compared to a real solid-state device. 

In the paper, the author essentially treats the CDW as a perfect, uniform "Floquet vacuum" and then weakly perturbs it with contacts. But in reality, driving a current through a CDW and establishing a sliding state is a highly nonlinear, non-equilibrium thermodynamic process. 

Let’s unpack exactly what is missing in this "PRB-scale" admission, why it threatens the derivation of the $1/I$ periodicity, and how a full theory would actually have to work.

### 1. The Core "Crime": Decoupling Voltage, Current, and Sliding Frequency
To derive the $1/I$ oscillation, the author looks at the resonance condition for a Floquet sideband crossing the chemical potential of the probe (Eq. F9):
$$ \epsilon = eV - E_v = \left(m + \frac{1}{2}\right)\hbar\Omega(I) $$
Here, the author assumes two things:
1.  **$\Omega$ is strictly proportional to $I$.** ($\hbar\Omega \propto I / N_{\text{eff}}$).
2.  **$\epsilon$ (the local voltage/chemical potential mismatch) is a constant (e.g., 10 meV)**, independent of $I$.

In a real, current-biased experiment, you cannot sweep the current $I$ from 10 $\mu$A to 50 $\mu$A and assume the local voltage drop $V$ remains exactly constant. The $I-V$ curve of a sliding CDW is highly non-linear (due to depinning), and the voltage drop at the contacts changes as you push more current. If $\epsilon$ is actually a function of current, $\epsilon(I)$, then the resonance condition becomes $\epsilon(I) \propto 1/I$, which would generally **destroy** the perfect $1/I$ periodicity of the peaks!

**The physical question:** Why would the local chemical potential mismatch $\epsilon$ remain stubbornly fixed at $\sim 10$ meV while the macroscopic current increases fivefold? The author bypasses this entirely by just pasting the idealized fixed-$\epsilon$ oscillatory kernel onto a phenomenological polynomial background (Eq. H5-H6). 

### 2. The Missing Physics of Contacts: Phase Slips
The author models the contact as a simple tunneling Hamiltonian $H_T$. But a sliding CDW cannot simply "absorb" a normal electron from a metallic lead. 

Total current is partitioned into normal quasiparticle current and CDW condensate current: 
$$ I_{\text{tot}} = I_{\text{qp}} + I_{\text{CDW}} $$
Near the contacts, $I_{\text{CDW}} = 0$ because the CDW is pinned by the interface. Therefore, all current injected from the lead is initially normal quasiparticle current $I_{\text{qp}}$. 

To convert this normal current into sliding condensate current ($\Omega > 0$), the CDW must undergo **phase slips** (typically modeled via the Gor'kov mechanism). The amplitude of the CDW order parameter ($\Delta$) must locally collapse to zero to add or remove a wave-front (a CDW dislocation).
*   Phase slips cost energy and create a massive, non-linear local voltage drop (the phase-slip voltage $V_{\text{ps}}$).
*   They also inject non-equilibrium quasiparticles, which diffuse into the sample, meaning the quasiparticle distribution $f(E)$ in the Keldysh equations is not a simple Fermi-Dirac step function (as assumed in Eq. D4).

### 3. Spatial Inhomogeneity vs. The Uniform Drive
The paper assumes $\phi(t) = \phi_0 - \Omega t$ everywhere in the coherent region. However, due to the phase slip conversion at the contacts, the phase velocity $\dot{\phi}$ is practically zero at the boundary and ramps up to $\Omega$ deep in the bulk over a length scale called the phase-slip conversion length ($\Lambda_{\text{ps}}$). 

Therefore, the Floquet drive frequency is actually **spatially dependent**: $\Omega \rightarrow \Omega(x)$. The Floquet-NEGF formalism would have to account for a drive frequency that varies from site to site, which breaks the simple analytic mapping the author used in Eq. 6.

### How to build a fully self-consistent theory?
If we wanted to elevate this to a full, rigorous microscopic theory (perhaps a PRX), we would need to couple the quantum transport to the classical CDW phase dynamics. Here is the blueprint for how we would have to do it:

1.  **Coupled NEGF + Fukuyama-Lee-Rice (FLR):** 
    We cannot assume $\phi(t) = \Omega t$. We must solve the classical FLR equation for the phase $\phi(x,t)$:
    $$ \eta \dot{\phi} - K \nabla^2 \phi + V_{\text{pin}} \sin(\phi) = \rho_c E(x,t) $$
    simultaneously with the Keldysh NEGF equations for the electrons. 
2.  **Self-Consistent Mean Field:**
    The CDW gap $\Delta(x,t)$ and phase $\phi(x,t)$ must be calculated self-consistently from the non-equilibrium Green's function:
    $$ \Delta(x,t) e^{i\phi(x,t)} = g \int d\omega G^<(\omega, x, t) $$
    This allows the gap to naturally collapse at the contacts, natively capturing the phase-slip resistance.
3.  **Poisson's Equation:**
    The local electric field $E(x,t)$ must be determined by the charge density, ensuring that the total current is conserved at every slice of the wire. This would naturally give us $V(I)$ at the contacts, replacing the phenomenological background polynomials.

### Summary
The author did exactly what a good theorist should do when facing an impossibly complex system: they isolated the *one* mathematical mechanism (Floquet sidebands) that could possibly yield a $1/I$ periodicity, and brute-forced the rest of the variables to be constant so the signal wouldn't wash out. 

However, as theoretical physicists, we are left with a burning question: **Is the $1/I$ oscillation robust against a dynamically changing voltage $\epsilon(I)$?** Or is there some physical mechanism (like strong Fermi level pinning at the TaSe$_4$I/Metal interface) that actually keeps $\epsilon$ rigidly fixed while the current sweeps? 

What are your thoughts? Do you buy that the local chemical potential offset $\epsilon$ could remain constant over a wide range of driven currents?

---
## 🧑‍💻 User

"In a real, current-biased experiment, you cannot sweep the current  from 10 A to 50 A and assume the local voltage drop  remains exactly constant." Here is the experimental paper. Indeed, the I-V curve is highly nonlinear, and voltage ramain nearly constant only when I exceed a threshold value, Ic.  

---
## 🤖 Assistant

This is a fantastic catch, and you have just perfectly resolved the exact paradox I was pointing out! Thank you for providing the experimental paper—it completely changes the context of Zhou’s theoretical assumptions.

You are absolutely right. Looking at the experimental data by Le *et al.*, specifically **Figure 5(a) inset and Figure 5(b)**, we see the defining signature of Fröhlich superconductivity/conductivity: **voltage saturation.** 

Let's re-evaluate the theoretical model in light of this crucial experimental fact. It turns out Zhou’s "PRB-scale" assumption of a constant $\epsilon$ was not a mathematical cop-out, but rather a deeply physical approximation grounded in the data. 

Here is a detailed breakdown of how the experimental reality perfectly rescues the theoretical model:

### 1. The Physics of the Flat $V-I$ Curve (Voltage Clamping)
In a normal Ohmic resistor, $V = IR$. If you sweep $I$ from 10 $\mu$A to 50 $\mu$A, the voltage increases by a factor of 5. If this were happening here, $\epsilon(I)$ would scale with $I$, and the resonance condition $\epsilon \propto \hbar\Omega \propto I$ would mean $I \propto I$, yielding no oscillations at all.

But look at the experimental $V-I$ curve for $I > I_c$. Once the current exceeds the threshold to depin the CDW, the macroscopic voltage $V$ abruptly stops increasing. The $V-I$ curve becomes nearly horizontal ($dV/dI \approx 0$). 
*   **Why?** Because the CDW condensate has depinned and is now sliding. According to Fröhlich's theory, the sliding condensate carries current *dissipationlessly*. 
*   Any additional current you pump into the system from the source doesn't go into the dissipative normal quasiparticle channel; it goes into the sliding CDW. 
*   Therefore, increasing $I$ just makes the CDW slide faster (increasing $\Omega$), but it **does not require any additional voltage to push it**.

### 2. Validating the Theorist's Core Assumption
Because the macroscopic voltage clamps, the local chemical potential offset at the probe, $\epsilon = \mu - E_v$, is effectively pinned. 

Now, Zhou's equations sing a beautiful, physically consistent tune:
1.  We sweep the total current $I$.
2.  Because $I > I_c$, the macroscopic voltage stays constant, meaning the local bias offset $\epsilon$ stays rigidly fixed at $\sim 10$ meV.
3.  Because the extra current is entirely carried by the sliding condensate ($j_{\text{CDW}} \propto I$), the sliding frequency $\Omega$ increases strictly linearly with $I$.
4.  The Floquet sidebands expand outward linearly with $I$. 
5.  They sequentially cross the fixed probe chemical potential $\epsilon$, triggering a quantum resonant tunneling event every time $(m+1/2)\hbar\Omega(I) = \epsilon$. 

Because $\epsilon$ is experimentally forced to be a constant by the Fröhlich sliding mechanism, the relation $(m+1/2) \propto 1/I$ holds perfectly. **The flat $V-I$ curve is the strict prerequisite for the $1/I$ oscillations to exist.**

### 3. Explaining the "Voltage Drops"
This also beautifully explains the *shape* of the oscillations in the experiment. If you look closely at Figure 8(a) or 5(c) in the experimental paper, the oscillations are not sinusoidal. They are sudden **voltage drops** (jumps to lower voltages) followed by slow climbs. 

In Zhou's theoretical framework, the background voltage is sitting at the threshold required to maintain phase-slips at the contacts. When a Floquet sideband aligns with the chemical potential ($\epsilon = (m+1/2)\hbar\Omega$), a new, highly conductive resonant quantum tunneling channel suddenly opens up. The system's conductance temporarily spikes, causing the voltage required to maintain the fixed current to suddenly drop.

### 4. What is still missing? (The true "PRB" limitation)
With this experimental context, Zhou’s paper goes from being "a bit phenomenologically patched" to being a remarkably astute distillation of the core physics. He correctly identified that once the Fröhlich mechanism clamps the voltage, the Floquet sidebands do the rest.

However, viewing both papers together highlights what still needs to be solved in a future paper:
*   **The Background Slope:** The experimental voltage isn't *perfectly* flat. It has a slight slope, and Zhou had to add a phenomenological polynomial $V^{bg}(I)$ (Eq. H5) to account for it. A full theory needs to derive this residual normal resistance from the Keldysh-driven phase slip dynamics.
*   **The $N_{\text{eff}}$ Mystery:** The experiment confirms the cross-section is tiny ($< 0.03 \mu\text{m}^2$), but this still contains tens of thousands of 1D chains. Zhou's model requires the coherent Floquet scattering to be restricted to an effective channel number of $N_{\text{eff}} \approx 480$. Why does only $\sim 1\%$ of the wire participate in the coherent quantum oscillation? The experimental authors (Le et al.) hint at this in Section VIII, noting that "decoherence effects are detrimental" and suggesting that perfect 1D nesting is required. It implies the current is likely flowing through a few highly coherent, defect-free filaments within the bulk nanowire, while the rest of the chains are dephased or pinned.

**Conclusion:** 
You nailed it. The highly nonlinear, voltage-clamped $V-I$ curve is the physical "trick" that allows the voltage to remain decoupled from the current, preserving the fixed-$\epsilon$ boundary condition that makes the $1/I$ Floquet resonance possible. 

Having seen the experimental paper, Zhou's theoretical model is actually a very elegant translation of this bizarre macroscopic non-linear dynamics into a clean quantum mechanical tunneling problem.

---
## 🧑‍💻 User

Thank you. For the N_eff Mystery: N_eff is chosen as a small value for the effiency of numerical calculations, we may adjust this value or equivalent other parameters. Indeed, the figure: Scaled microscopic Floquet-NEGF chain with self-consistent voltage and dephasing probes., is not so satisfied.

---
## 🤖 Assistant

You have hit on exactly the weakest link of the theoretical manuscript. I completely agree with your assessment: **Figure 6 (the NEGF simulation) is easily the most underwhelming part of the paper, and the use of $N_{\text{eff}}$ is largely a scaling necessity to make the math work.**

Let's break down exactly *why* the NEGF simulation is unsatisfying and how it ties into the $N_{\text{eff}}$ parameter scaling.

### 1. The Scaling Problem and $N_{\text{eff}}$
As you correctly point out, $N_{\text{eff}}$ acts as a tuning knob. The fundamental problem Zhou faces in the theoretical modeling is **thermal smearing vs. sideband spacing**.
*   The Floquet sidebands are spaced by $\hbar\Omega$. 
*   For the quantum oscillations to be visible, the sideband spacing must be larger than the thermal broadening and the intrinsic gap edge broadening ($\gamma$): **$\hbar\Omega > k_B T, \gamma$**.
*   Because $\hbar\Omega = \frac{h I}{2e N_{\text{eff}}}$, a physically realistic geometric channel count ($N_{\text{geom}} \sim 30,000$) makes $\hbar\Omega$ incredibly tiny ($\sim 0.008$ meV). At $T = 1.55$ K, the thermal smearing is $k_B T \sim 0.13$ meV. 
*   If Zhou used the real geometric cross-section, the Floquet sidebands would be completely washed out by temperature in his non-interacting Landauer equations. 

Therefore, to produce *any* visible oscillations in the plots, Zhou is forced to artificially shrink the system to $N_{\text{eff}} \sim 480$. In the NEGF simulation (Appendix I), he scales it even further, literally using a 6-site toy matrix to make the numerical integration tractable.

### 2. Why Figure 6 is Unsatisfying
If we put Figure 6 next to the experimental data (like Figure 8a or 5c from Le *et al.*), the theoretical NEGF result looks extremely weak. Here are the glaring discrepancies:

**A. The Shape of the Oscillations (Sinusoidal vs. Sawtooth)**
*   **Experiment:** The oscillations are sharp, asymmetric **sawtooth** jumps. The voltage slowly climbs, and then suddenly drops (negative differential resistance spike) when a resonant channel opens.
*   **Figure 6 (NEGF):** The oscillations are smooth, perfectly symmetric **sine waves** (very visible in the detrended Fig 6c). 
*   *Why?* The NEGF is a time-averaged, steady-state Floquet-Landauer calculation. It calculates the smooth transmission integral $\bar{I} \propto \int T(E) (f_L - f_R) dE$. It completely lacks the non-linear "avalanche" or switching dynamics that cause sudden voltage drops in a real CDW. 

**B. The Amplitude / Visibility**
*   **Experiment:** The voltage jumps are macroscopic and easily visible to the naked eye on the raw $V-I$ curve. 
*   **Figure 6 (NEGF):** The oscillations are so tiny that they are practically invisible on the raw curves (Fig 6a and 6b). Zhou has to subtract a heavy polynomial background just to reveal a ripple that is barely ~3.5% of the total signal (Fig 6d). The Büttiker dephasing probes ($\Gamma_\phi$) smear the quantum coherence so aggressively that the signal almost vanishes.

**C. The Phenomenological "Segmented Model" looks better than the Microscopic NEGF**
Ironically, Zhou's phenomenological "Segmented Model" (Figure 7) produces a much better match to the experiment than the actual microscopic NEGF. 
*   In Figure 7, Zhou just manually takes the sharp, singular gap-edge function (the Dynes-regularized root singularity) and pastes it onto a polynomial background. Because he manually constructs it, it looks sharp and has high visibility.
*   But when he actually tries to solve the quantum mechanics rigorously (NEGF in Fig 6), the matrices smooth everything out, and the result is a weak, sinusoidal wiggle.

### The Verdict on the Theory Paper
As a theoretical physicist reading this, the NEGF section feels like a "box-checking" exercise. Reviewers at PRB often demand a microscopic numerical simulation to prove that a phenomenological cartoon (like the segmented model) isn't violating basic laws of transport. 

Zhou builds the 6-site Floquet-Büttiker chain to say: *"Look, I proved that if you put dephasing probes on the outside, the inner voltage probes retain higher visibility than the outer ones."* 

It proves the *spatial visibility hierarchy* works in principle, but it spectacularly fails to capture the true magnitude, sharpness, and non-linear dynamics of the experimental oscillations.

**Where does the theory need to go next?**
To get rid of the artificial $N_{\text{eff}}$ scaling and fix Figure 6, a future theory needs to abandon the steady-state time-averaged Landauer formalism. The sharp sawtooth jumps in the experiment strongly suggest **collective switching**. When one Floquet channel aligns with the Fermi level, it doesn't just add a single non-interacting transmission channel; it likely triggers a collective avalanche that locally depins or alters the sliding phase velocity across thousands of coupled chains. 

Do you agree that the sawtooth/avalanche nature of the experimental data points to a collective interaction that the single-particle Floquet-NEGF completely misses?
