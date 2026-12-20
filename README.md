# Pipe Flow & Techno-Economic Optimizer

A modular Python engineering tool for single-line industrial pipe sizing and lifecycle **Total Annualized Cost (TAC)** optimization. Instead of relying on hardcoded pipe diameters or rough textbook estimates, the engine reads an external ASME B36.10M Schedule 40 catalog (`pipe_catalog.csv` or `.xlsx`), solves implicit Colebrook–White hydraulics with fittings and elevation head, and enforces four industrial EPC line-sizing constraints to select the most economical feasible pipe.

![Pipe Diameter Techno-Economic Trade-Off](total_annualised_cost_tradeoff.png)

*This sample run was executed for a 100 m carbon steel water line with a discharge of $0.015\text{ m}^3/\text{s}$, four 90° elbows, 1 globe valve, and $+10\text{ m}$ of uphill lift (elevation). The **5 in** pipe was cheapest on paper (approximately ₹1.99 L/yr) but was rejected as a non-standard EPC size, automatically selecting **6 in Schedule 40** (approximately ₹2.04 L/yr, $v = 0.80\text{ m/s}$, frictional pressure drop $= 0.068\text{ bar/100 m}$). Notice that annual OPEX plateaus around ₹1.26 L/yr for larger pipes (8 in – 12 in) due to the minimum pumping energy required to overcome the $+10\text{ m}$ static elevation lift.*

---

## Repository Map & Pipeline Flow

The project follows a strict one-way modular architecture:

**Data Layer** (`pipe_catalog.csv`) $\rightarrow$ **Module 1** (`friction_solver.py`) $\rightarrow$ **Module 2** (`hydraulics.py`) $\rightarrow$ **Module 3** (`economics.py`) $\rightarrow$ **Module 4** (`optimizer.py`) $\rightarrow$ **Verification** (`verify.py`)

```text
Pipe_Flow_Economic_Optimizer/
├── friction_solver.py                  # Reynolds number & iterative Colebrook–White solver
├── hydraulics.py                       # Darcy–Weisbach, Crane TP-410 K-helper, static head & power
├── economics.py                        # Annual OPEX, parametric & vendor-quote CAPEX (CRF), TAC
├── optimizer.py                        # Catalog loader (custom CSV/XLSX supported), EPC filter & TAC plot
├── pipe_catalog.csv                    # ASME B36.10M Schedule 40 carbon steel catalog (NPS 1 in – 12 in)
├── verify.py                           # Custom pure-Python verification suite (10/10 checks)
├── total_annualised_cost_tradeoff.png  # Generated CAPEX / OPEX / TAC trade-off chart
└── README.md                           # Documentation & engineering basis
```

---

## Core Engineering Equations

### 1. Flow Regime & Friction Factor (`friction_solver.py`)
* **Reynolds Number:**
  $$Re = \frac{\rho v D}{\mu}$$
  where $\rho$ is fluid density ($\text{kg/m}^3$), $\mu$ is dynamic viscosity ($\text{Pa}\cdot\text{s}$), $v$ is fluid velocity ($\text{m/s}$), and $D$ is pipe inner diameter ($\text{m}$).
* **Stagnant Flow ($Re = 0$):** $f = 0$
* **Laminar Flow ($Re < 2300$):** Exact Hagen–Poiseuille relation:
  $$f = \frac{64}{Re}$$
* **Turbulent Flow ($Re \ge 2300$):** Implicit Colebrook–White equation solved via Newton–Raphson starting from a Haaland initial guess:
  * **Colebrook–White Equation:**
    $$\frac{1}{\sqrt{f}} = -2 \log_{10}\left(\frac{\varepsilon / D}{3.7} + \frac{2.51}{Re\sqrt{f}}\right)$$
  * **Haaland Initial Guess:**
    $$\frac{1}{\sqrt{f_0}} = -1.8 \log_{10}\left[\left(\frac{\varepsilon / D}{3.7}\right)^{1.11} + \frac{6.9}{Re}\right]$$

### 2. Plant Hydraulics (`hydraulics.py`)
* **Fluid Velocity:** $v = \frac{4Q}{\pi D^2}$
* **Major Friction Loss (Darcy–Weisbach):** $\Delta P_{\text{major}} = f \frac{L}{D} \frac{\rho v^2}{2}$
* **Minor Fitting Loss (Crane TP-410):** $\Delta P_{\text{minor}} = K_{\text{total}} \frac{\rho v^2}{2}$
* **Signed Static Elevation Head:** $\Delta P_{\text{static}} = \rho g \Delta z$ (set to `0.0` at zero flow; $g = 9.80665\text{ m/s}^2$)
* **Frictional Pressure Gradient ($\Delta P / 100\text{ m}$, excluding static head):**
  $$\Delta P_{100\text{m}} = \frac{\Delta P_{\text{major}} + \Delta P_{\text{minor}}}{L} \times \frac{100}{10^5}\;\text{bar/100 m}$$
* **Pump Shaft Power (with downhill gravity clamping):**
  $$P_{\text{shaft}} = \frac{\max(0,\; \Delta P_{\text{major}} + \Delta P_{\text{minor}} + \Delta P_{\text{static}}) \cdot Q}{\eta}$$

### 3. Techno-Economics (`economics.py`)
* **Annual Electricity OPEX:** $\text{OPEX} = \left(\frac{P_{\text{shaft}}}{1000}\right) \times H_{\text{op}} \times C_{\text{elec}}$
* **Installed Pipe Cost:** $C_{\text{installed}} = (1 + F) \times (\text{Cost\_per\_m} \times L)$
* **Capital Recovery Factor:** $\text{CRF} = \frac{i(1+i)^n}{(1+i)^n - 1}$ (reduces to $1/n$ when $i = 0$)
* **Annual CAPEX & TAC:** $\text{CAPEX}_{\text{annual}} = C_{\text{installed}} \times \text{CRF}$, and $\text{TAC} = \text{CAPEX}_{\text{annual}} + \text{OPEX}$

### 4. EPC Line-Sizing Constraints (`optimizer.py`)
Every catalog pipe is checked independently against four plant criteria: minimum velocity ($v_{\min}$), maximum velocity ($v_{\max}$), maximum frictional pressure gradient ($\Delta P / 100\text{ m}$), and standard EPC procurement size (`Common_EPC_Size`).

---

## Verification Summary (`verify.py` — 10/10 Passed)

All four modules are verified end-to-end against analytical solutions, literature benchmarks, physics edge cases, and input guardrails via `python verify.py`:

| # | Verification Check | Benchmark / Physics Basis | Tolerance / Criterion | Status |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Laminar Flow ($Re = 1000$) | Exact Hagen–Poiseuille ($f = 64/Re = 0.064$) | Rel. error $< 10^{-6}$ | PASS |
| 2 | Turbulent Flow ($Re = 10^5$, $\varepsilon/D = 0.001$) | Published Moody / Colebrook–White ($f = 0.022174$) | Rel. error $< 0.1\%$ | PASS |
| 3 | Fitting Resistance ($K_{\text{total}}$) | Crane TP-410 ($4 \times 90^\circ$ elbows + 1 globe valve $\Rightarrow K_{\text{total}} = 9.0$) | Rel. error $< 10^{-6}$ | PASS |
| 4 | Static Elevation Head Separation | $+10\text{ m}$ lift adds exact $\rho g \Delta z = 97.87\text{ kPa}$ | Rel. error $< 10^{-4}$ | PASS |
| 5 | Frictional Gradient Invariance | `dP_per_100m_bar` unaffected by $+10\text{ m}$ elevation | Rel. error $< 10^{-6}$ | PASS |
| 6 | Steep Downhill Gravity Clamping | $\Delta z = -50\text{ m}$ clamps `Pumping Power` to `0.0 W` | Exact (`== 0.0`) | PASS |
| 7 | Zero-Flow Idle OPEX | $Q = 0\text{ m}^3/\text{s}$ produces zero electricity cost | Exact (`== 0.0`) | PASS |
| 8 | Zero-Flow TAC = CAPEX | $Q = 0\text{ m}^3/\text{s} \Rightarrow \text{TAC} = \text{Annual CAPEX}$ | Rel. error $< 10^{-6}$ | PASS |
| 9 | EPC Standard Size Override | `only_common_epc=True` $\rightarrow$ `6 in`; `False` $\rightarrow$ `5 in` | Exact NPS match | PASS |
| 10 | Input Validation Guardrail | Invalid `operating_hours = 9000` ($> 8760$) | Raises `ValueError` | PASS |

---

## Data Sources & Pricing Basis

* **Pipe Dimensions & Unit Weights:** ASME B36.10M (Schedule 40 welded/seamless wrought carbon steel pipe); inner diameter derived transparently as `Inner_Diameter_m = (OD_mm - 2 * Wall_Thickness_mm) / 1000`.
* **Surface Roughness:** New commercial carbon steel absolute roughness $= 0.045\text{ mm}$ (`0.000045 m`), per Moody (1944) and Crane Technical Paper No. 410 (TP-410).
* **Minor Losses & Sizing Guidelines:** Fitting resistance coefficients ($K$) from Crane TP-410; liquid velocity and frictional $\Delta P / 100\text{ m}$ guidelines based on standard chemical plant practice (*Perry's Chemical Engineers' Handbook* / *Towler & Sinnott*).
* **Pipe Material Pricing (`pipe_catalog.csv`):** Bare seamless carbon steel (ASTM A106 Gr. B, Schedule 40) supply cost computed as `ASME Unit Weight (kg/m) × Market Rate (₹/kg)` using indicative Indian-make ex-mill base rates (May 2026, ex-GST; ref: Steel Pipes Factory ASTM A106 Gr. B Indian-Make Price List).

---

## How to Run (or Use Your Own Catalog)

1. **Install required Python libraries:**
   ```powershell
   pip install pandas openpyxl matplotlib
   ```
2. **Run the optimizer and generate the trade-off chart:**
   ```powershell
   python optimizer.py
   ```
3. **Run the 10-check verification suite:**
   ```powershell
   python verify.py
   ```
4. **Plug in your own vendor quotes or pipe materials (e.g., SS316 / PVC):**
   Edit `pipe_catalog.csv` in Excel (or pass any `.xlsx` file to `load_pipe_catalog()`) and update `Inner_Diameter_m`, `Roughness_m`, and `Cost_per_m_INR`—no Python code edits required.

---

## Scope, Assumptions & Future Roadmap (v2)

* **Currently Modeled (v1.0):** Steady-state, incompressible, single-phase, Newtonian, isothermal liquid flow in circular pipes; annualized bare-pipe + installation-factor CAPEX and electrical pumping OPEX.
* **Planned Extensions (v2):** Electricity tariff break-even sensitivity chart, centrifugal pump head-curve & NPSH/cavitation check, compressible gas / two-phase flow, branched pipe networks, ASME B31.3 wall-thickness stress checks, and `pytest` CI integration.