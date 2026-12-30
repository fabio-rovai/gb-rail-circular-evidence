# GB rail circular evidence

This data repository contains the data and scripts behind four studies of reuse on Britain's railway. The studies cover contracts ending from 2027 to 2031, how to read reuse figures and the age of train fleets. All data comes from public sources, and the contract and fleet age numbers can be rebuilt from the files here.

- [241 rail contracts end by 2031. Each is a chance to ask for reuse](https://gov.tesseract.academy/research/rail-contracts-ending-2027-2031)
- [60% or 7%? How to read a railway reuse figure](https://gov.tesseract.academy/research/railway-reuse-figures)
- [Ballast weighs the most. Relaid rail could save far more carbon](https://gov.tesseract.academy/research/rail-material-pilot)
- [Nearly a third of Britain's rail vehicles are in fleets averaging over 20 years old](https://gov.tesseract.academy/research/train-fleet-age-reuse)

## How the contracts were chosen

We read 225,196 UK tender processes and kept 241 rail contracts with a stated end date between 2027 and 2031. We first sorted the contracts by rules, and then a language model read them again without seeing the first answer. We kept only the ones where both agreed. We then read every title by hand.

## Limits

When a tender notice does not mention "reuse", the full tender documents might still ask for it. The end dates are the ones that buyers have written in the notice, and some contracts will be extended. Many of the notices have no end date, so 241 is the minimum.

## Files

| File | What it holds |
|---|---|
| `data/rail_contracts_ending_2027_2031.csv` | The 241 contracts: notice reference, buyer, title, part family, end date |
| `data/first_and_second_reading.json` | 1,384 candidate contracts with both readings |
| `data/clean.json` | 732 contracts after removing fuel, cancelled notices and repeats |
| `data/fleet_age_2026.csv` | Vehicles and average age by operator, 31 March 2026 |
| `data/published_reuse_figures.csv` | The published reuse and recycling figures, with the source wording |
| `data/scotrail_lease_extensions_2026.csv` | Seven ScotRail lease extensions, 543 vehicles |
| `data/material_pilot_inputs.csv` | Every input to the material pilot, labelled evidence or assumption, with its source |
| `data/material_pilot_results.csv` | The material pilot results |
| `data/table-6313*.ods`, `data/table-6314*.ods` | Source tables from the Office of Rail and Road |
| `scripts/01` to `03` | Filter, sort and second reading (needs the yearly Find a Tender files) |
| `scripts/04` to `08` | Everything after that, from the files in `data/` |

## Run it

```
python3 scripts/04_finalise.py data/first_and_second_reading.json data/summary.json
python3 scripts/05_clean.py data/same.json data/clean.json
python3 scripts/06_labels.py data/clean.json data/rail_contracts_ending_2027_2031.csv
python3 scripts/08_material_pilot.py
uv run --with pandas --with odfpy python scripts/07_fleet_age.py
```

## Licence

Contains public sector information licensed under the Open Government Licence v3.0, from Find a Tender (Open Contracting Partnership copy) and the Office of Rail and Road. Our scripts are MIT licensed, and our labels are CC BY 4.0.
