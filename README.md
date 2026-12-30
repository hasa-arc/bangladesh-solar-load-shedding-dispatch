<p align="center">
  <img src="banner.webp" alt="Bangladesh Solar Load-Shedding Dispatch" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Lab-HasArc-7C3AED" alt="Lab HasArc">
  <img src="https://img.shields.io/badge/IEEE%20ETFG-2027-1D4ED8" alt="IEEE ETFG 2027">
  <img src="https://img.shields.io/badge/rooftop-solar-F59E0B" alt="Rooftop solar">
  <img src="https://img.shields.io/badge/coordinated-dispatch-0F766E" alt="Coordinated dispatch">
  <img src="https://img.shields.io/badge/causal-scheduling-16A34A" alt="Causal scheduling">
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-EAB308" alt="License MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-009688" alt="Python">
</p>

**Bangladesh Solar Load-Shedding Dispatch** is a simulation study of coordinated rooftop solar, flexible demand and storage dispatch against Bangladesh recorded unserved demand. It separates the electricity shortfall into capacity-to-peak-generation gap, system losses and unserved demand, then tests how much unserved demand smart management can cover by month and hour — and what residual, burden and cyber stress remain.

## ✨ Highlight features

- **Drain decomposition first** — capacity gap (MW), system losses (%) and unserved demand (GWh) kept in separate units, never summed.
- **Chronological six-city solar** — NASA POWER hourly irradiance, 2023–2025, matched by timestamp, not a mean profile.
- **Causal-commit dispatch** — flexible load planned from trailing 30-day expectation, committed at solar hours, forecast error wasted honestly.
- **Residual, not just percentage** — June and late-night residual wall reported beside every reduction claim.
- **Guardrail burden** — eligible flexible caps beside technical caps; exclusion visible, not hidden.
- **Cyber stress** — fleet offline, adversarial false dispatch as peak-load injection, coordinated-trip sudden loss.
- **LP optimality bound** — clairvoyant linear-programming benchmark beside the causal heuristic.
- **Reproducible** — cleaned 25,174-row hourly series, code and result JSON files in this repository.

## Coordinated rooftop solar, flexible demand and storage dispatch against Bangladesh recorded unserved demand.

Code and result files for the IEEE ETFG 2027 manuscript:

> **Where Does Bangladesh's Produced Energy Go? Testing Whether Smart Management with Rooftop Solar Can Cover the Drain: Coordinated Dispatch, Residual Unserved Demand and Cyber Stress**
> Muhammad Tasnimul Hasan, Department of Computer Science and Engineering, Manarat International University, Dhaka, Bangladesh.

## What this repository does

Bangladesh produces electricity, buys electricity from abroad, and still has load shedding. This project asks where produced energy goes, and whether smart management with rooftop solar can cover the drain.

The shortfall is separated into three quantities with different units, never summed:

1. **Capacity-to-peak-generation gap** (MW at a moment) — installed capacity that does not become maximum generation under fuel, payment and outage constraints.
2. **System losses** (% of generated energy) — around 10%, with no published technical-versus-theft split.
3. **Unserved demand** (GWh, hour by hour) — recorded load shedding, the slice people experience.

Rooftop solar with smart management is tested **only against unserved demand**: 5,033.398 GWh of recorded load shedding in hourly records for 2023–2025, concentrated in April–September and at late night.

**Smart management** is defined measurably as coordinated dispatch of rooftop solar, storage and flexible demand under causal scheduling — not institutional reform in general.

### Headline result

At 3,000 MWp rooftop solar with 1,000 MW / 4,000 MWh storage, coordinated dispatch reduces recorded unserved demand by **61.35%** in simulation, leaving **1,945.163 GWh** residual. At 5,500 MWp, reduction reaches **69.41%**.

Read the headline as a band, not a point:

| Reading | Reduction at 3,000 MWp |
|---|---|
| Midnight-imputed bound | 58.08% |
| Observed records (headline) | 61.35% |
| Clairvoyant LP upper bound | 67.84% |

Year-specific reduction at 3,000 MWp is 57.06% in 2023, 63.07% in 2024 and 82.39% in 2025, as recorded unserved demand collapsed in 2025. June and late-night residual remains the binding problem. The capacity-to-peak-generation gap and system losses are not repaired by solar.

Results are unconstrained aggregate energy-balance potentials under national wheeling, not delivered feeder relief or field forecasts.

## Inputs

| Input | Source |
|---|---|
| Hourly generation, demand and load-shedding records, Bangladesh | Mendeley Data, DOI [10.17632/vpk8spw2mm.1](https://doi.org/10.17632/vpk8spw2mm.1) |
| Solar irradiance | NASA POWER hourly `ALLSKY_SFC_SW_DWN`, renewable-energy community, local solar time, accessed 30 December 2026 |
| Sector figures | Bangladesh Power Development Board (BPDB), *Annual Report 2022-23* and *Annual Report 2024-25* |

### Solar cities

Chronological hourly irradiance, equally weighted across six cities:

| City | Latitude | Longitude |
|---|---|---|
| Dhaka | 23.81 | 90.41 |
| Chattogram | 22.36 | 91.78 |
| Rajshahi | 24.37 | 88.60 |
| Khulna | 22.85 | 89.54 |
| Sylhet | 24.90 | 91.87 |
| Rangpur | 25.74 | 89.25 |

Equal weights are a regional approximation, not a rooftop-capacity distribution. A Dhaka-heavy population-weighted sensitivity is reported in the manuscript.

## Cleaning

- Complete years 2023–2025, on-hour rows only: **25,174 rows**, **5,033.398 GWh** recorded unserved demand.
- Rows retained only when generation, demand and load shedding are present, load shedding is 0–5,000 MW, and generation/demand do not exceed 30,000 MW.
- Half-hour snapshots excluded; counting them inflated the recorded gap by 197.3 GWh.
- Missingness: 1,130 of 26,304 expected hours absent — 1,096 absent 00:00 rows and 34 scattered hours. Missing hours are omitted, not treated as zero. Battery state and flexible commitments carry across them.
- Fiscal-year aggregation is 12–13% below BPDB energy not served, consistent with absent midnights and cleaning exclusions.
- `cleaned_hourly_series.csv` contains the retained series: datetime, year, month, hour, gap (MW), solar output per kWp, and trailing expected gap (MW).

## Model

Four cases are compared:

| Case | Meaning |
|---|---|
| A1 | Solar only |
| A2 | Solar + storage |
| A3 | Solar + flexible demand |
| A4 | Coordinated solar + storage + flexible demand |

### Storage

- Central: 1,000 MW / 4,000 MWh, 85% round-trip efficiency, initial state of charge 400 MWh.
- Before 17:00, discharge only against residual above 500 MW, state-of-charge floor 2,000 MWh. From 17:00, floor 400 MWh.
- Charge and discharge efficiencies are each √0.85.

### Flexible demand

Effective cap = load × shiftable fraction × participation. Base loads follow reported electric three-wheeler charging load and adviser-reported cooling and irrigation loads; shiftable and participation fractions are scenario assumptions, sensitised at half and double.

| Load | Window shift | Cap |
|---|---|---|
| Electric three-wheeler charging | 22:00–05:00 → 10:00–15:00 | 750 × 0.25 × 0.50 = 93.75 MW |
| Cooling pre-cooling (Apr–Sep, 20% rebound) | 15:00–22:00 → 10:00–15:00 | 6,000 × 0.10 × 0.50 = 300 MW |
| Irrigation (Feb–Mar) | Early-morning/evening → daytime | 2,000 × 0.10 × 0.50 = 100 MW |

### Causal-commit scheduling

Flexible schedules are planned from the trailing 30-day same-hour mean recorded gap. At the solar target hour, the planned shift is committed up to actual surplus and consumed regardless of the later origin-hour deficit. Origin benefit is capped by actual origin residual, so forecast error wastes committed energy rather than retroactively erasing it. No same-day clairvoyant information is used in headline results.

### Guardrails and cyber stress

- Guardrail-eligible fractions of 25%, 50% and 75% are sensitivity assumptions, not measured eligibility. Burden and exclusion are reported beside MW benefit.
- Cyber stress: solar fleet offline (25%, 50%), adversarial false dispatch in which compromised flexible load runs at the origin peak hour (peak-load injection, not merely non-shifting), combined offline + false dispatch, and coordinated-trip sudden loss at a reference solar hour.
- Attack fractions are stress grids, not probabilities. Sudden loss is not by itself a blackout claim.

## Files

| File | Purpose |
|---|---|
| `chronological_solar_run.py` | Cleaning, chronological six-city solar profile, A1–A4 ablation |
| `causal_commit_model.py` | Causal-commit flexible dispatch (headline model), guardrail and adversarial stress |
| `lp_benchmark.py` | Clairvoyant linear-programming upper bound |
| `cleaned_hourly_series.csv` | Retained 25,174-row hourly series |
| `chronological_results.json` | Ablation results by fleet size |
| `causal_commit_results.json` | Headline causal-commit results |
| `scaled_storage_results.json` | Storage scaled with fleet size |
| `adversarial_false_dispatch_results.json` | Adversarial false-dispatch stress |
| `lp_benchmark_results.json` | LP benchmark results |

## Run order

1. Download the hourly dataset (DOI above) and NASA POWER hourly irradiance for the six cities, 2023–2025.
2. Run `chronological_solar_run.py` — builds the cleaned series and solar profile, prints A1–A4 by fleet size.
3. Run `causal_commit_model.py` — headline causal-commit results, guardrail and cyber stress.
4. Run `lp_benchmark.py` — clairvoyant LP upper bound.

## Requirements

- Python 3.10+
- Standard library only for chronological and causal-commit runs
- `scipy` for the LP benchmark

## Limitations

- National wheeling is assumed; feeder hosting, voltage, reverse flow and curtailment are not modelled. Feeder-hosting proxies cap usable PV at 85% and 70%.
- Recorded load shedding undercounts latent demand; missing midnights distort night share.
- Flexible caps, eligible fractions, storage reserve and attack fractions are scenario assumptions.
- Equal-weighted six-city irradiance is a regional approximation, not feeder output.
- The capacity-gap reason split and technical-versus-theft loss split remain unpublished; no theft-share claim is made.
- Results are comparative simulation evidence, not field forecasts.

## Citation

If you use this code or data, please cite the manuscript and the original hourly dataset (DOI 10.17632/vpk8spw2mm.1).

## Licence

MIT
