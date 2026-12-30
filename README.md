# bangladesh-solar-load-shedding-dispatch

Coordinated rooftop solar, flexible demand and storage dispatch against Bangladesh recorded unserved demand. Code and result files for the IEEE ETFG 2027 manuscript "Where Does Bangladesh's Produced Energy Go? Testing Whether Smart Management with Rooftop Solar Can Cover the Drain".

## Inputs
- Hourly generation, demand and load-shedding records: Mendeley Data, DOI 10.17632/vpk8spw2mm.1
- Solar irradiance: NASA POWER hourly ALLSKY_SFC_SW_DWN, renewable-energy community, local solar time, six cities (Dhaka, Chattogram, Rajshahi, Khulna, Sylhet, Rangpur), accessed 30 December 2026
- Sector figures: BPDB Annual Reports 2022-23 and 2024-25

## Run order
1. `chronological_solar_run.py` — cleaning, chronological six-city solar profile, A1-A4 ablation
2. `causal_commit_model.py` — causal-commit flexible dispatch (headline model)
3. `lp_benchmark.py` — clairvoyant linear-programming upper bound

## Requirements
Python 3.10+, standard library only for chronological/causal runs; `scipy` for the LP benchmark.

## Results
Result JSON files in this repository reproduce the manuscript tables: ablation, causal-commit, scaled storage, adversarial false dispatch, and LP benchmark.

## Licence
MIT
