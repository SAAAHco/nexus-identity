# Data and analysis for "From scenarios to levers: A resource productivity identity for the water-energy-food nexus"

Zainab Ashkanani, Rabi Mohtar

Contact: Dr. Zainab Ashkanani (Ashkanani@saaah.co, ashkanani@tamu.edu)

## What this repository contains

The dataset of the United States demonstration with its sources, the entries and the reported results of the session of WEF Nexus Tool 2.0+, the scripts of the analysis and the results reported in the article. The demonstration is an outlook from the marketing year 2023/24 to 2035/36 for five grain and oilseed crops of the United States (corn, sorghum, wheat, rice and soybeans), which was compiled from official statistics and entered in the tool as a single session. The tool is freely accessible at https://wefnexustool.org/. The source code of the tool is not part of this repository.

## Nexus identity and nexus inequality

The article writes the land, water, energy and carbon totals of the tool, together with the dietary energy of the harvest, as sums of products of ratio links that start from population, which is the nexus identity. For a limited resource, the headroom h is the ratio of the available supply S to the requirement G, and the budget −ln h is the distance that the links have to cover when h is below one. The pace at which a step of T years closes this budget, ρ = ln(G⁰/G¹)/T, is the sum of the paces of the links (Eq. 11 of the article), and the gap closes within T* years if and only if this pace is at least (−ln h)/T*, which is the nexus inequality (Eq. 12 of the article).

The functions `pace`, `time_to_close` and `required_pace` of `code/nexus_model.py` implement the two equations, and `code/analysis.py` evaluates them for the groundwater of the demonstration. The outlook closes the budget at 0.40% per year, a pace at which the gap of 2023/24 would close only after 146 years, whereas the nexus inequality requires 2.16% per year, which is 5.4 times the pace of the outlook, to close the gap by 2050/51. These values are the entries `pace` and `nexus_inequality` of `results/analysis.json` and the rows of `results/table_pace.csv`.

## Files

| Path | Content |
|---|---|
| `data/sources/` | Source files that the scripts read and the pages from which values were typed, as published by the agencies; `MANIFEST.csv` lists them with their SHA-256 values |
| `data/case/provenance.md` | Every source of the dataset with its publication, the address from which it was retrieved and its SHA-256 value |
| `data/case/transcribed_inputs.json` | Values typed from tables that are published as PDF pages, with the file that holds each page |
| `data/case/iwms_2023_selected_tables.csv` | Tables of the 2023 Irrigation and Water Management Survey used in the study, in one tidy file (written by `code/iwms_tidy.py`) |
| `data/case/us_case_dataset.json` | The derived dataset with units and the list of the source files read (written by `code/build_dataset.py`) |
| `data/case/us_state_pumping.csv` | Irrigation water, pumping energy and energy intensity by state |
| `tool_runs/us_inputs.json` | The entries prepared for the tool: region data of the fifteen crop records and settings of the four scenarios (written by `code/build_dataset.py`) |
| `tool_runs/records/us_case_entries.json` | The entries as they were recorded in the session, for each of the four scenarios |
| `tool_runs/records/us_case_report.txt` | Text of the report pages of the tool for the session |
| `tool_runs/screenshots/` | Screens of the tool in the recorded state: region data editor (food, water and fertilizer pages) and report pages (food, water and nexus) |
| `results/us_case.json` | Everything the tool reported for each scenario: food balance by crop, totals of the food, water and energy modules and the nexus summary |
| `results/verification.txt` | Result of the independent recalculation of the session (written by `code/verify_run.py`) |
| `results/analysis.json`, `results/table_*.csv` | Scenario totals, closure of the identity, attribution by the logarithmic mean Divisia index and by the Shapley value, elasticities, exchange rates, headroom of groundwater with the pace of its budget and the nexus inequality (`table_pace.csv`), and resource intensity of dietary energy (written by `code/analysis.py`) |
| `results/analysis_extra.json` | Paths of every total and their concentration, totals by crop, attribution of the intensity changes, lever plane of the groundwater headroom, responses to alternative coefficients and changes of the links in the outlook (written by `code/analysis_extra.py`) |
| `code/nexus_model.py` | The accounting equations of the article written out independently of the tool, the nexus identity as a chain of links, and the instruments built on it, including the pace of a budget and the nexus inequality |
| `code/figstyle.py`, `code/schematics.py`, `code/figures.py`, `code/si_plots.py`, `code/paperdata.py` | Scripts that draw the figures of the article and of its supplementary material from the result files |

## Scenarios

| Key in the files | Scenario | Content |
|---|---|---|
| `scenario1` | BAU | Business as usual, marketing year 2023/24 |
| `scenario2` | S1 | Outlook to 2035/36 |
| `scenario3` | S2 | S1 with the efficiency levers: irrigation water per hectare multiplied by 0.85 and nitrogen rate by 0.90 |
| `scenario4` | S3 | S2 with the mix levers: groundwater share of the irrigation water reduced from 78.2% to 68.2% and the generation mix of 2035 |

The tool holds a baseline and three scenarios in one session. Each crop has three records in the region data of the session (for example `Corn 2023`, `Corn 2035` and `Corn 2035 E`), so that the coefficients of a scenario are those of the record selected in it.

## Fields of the entries

The crop records in `tool_runs/us_inputs.json` and `tool_runs/records/us_case_entries.json` carry the field names of the region data editor of the tool.

| Group | Field | Meaning and unit |
|---|---|---|
| `food` | `production`, `import`, `export` | Production, imports and exports in metric tons; the export entry holds exports plus the change of stocks, so that production plus imports minus this entry equals domestic use |
| `food` | `yield` | Yield in metric tons per harvested hectare |
| `water` | `waterRequirementIrrigated` | Irrigation water in cubic meters per harvested hectare |
| `agriculture` | `initialharvesting`, `initialtillage`, `initialplanting`, `initialspraying` | Energy of field operations in kJ per hectare; the whole field energy is entered under tillage |
| `fertilizer` | `nitrogenRequirement`, `pRequirement`, `kRequirement` | Rates of nitrogen, phosphate and potash in kg per hectare |
| `nutrition` | `energy`; `protein`, `fats`, `carbs`, `fiber`, `sugar`, `water`; `edible` | Dietary energy in kcal per 100 g; contents in g per 100 g; edible portion in percent |
| `cost` | `costOfProduction`, `importUSDTon`, `exportUSDTon`, `sellingPrice`, `retailPrice` | Cost of production and prices in USD per metric ton |

The settings of a scenario are the shares of groundwater, surface water and treated wastewater in the irrigation water (`water_mix`, percent), the energy intensity of each water source (`e_kj_m3`, kJ per cubic meter), the available volume of each source (`availability`, cubic meters; `null` means that the source was not assessed), the shares of the energy carriers in the energy for water (`fuel_mix`, percent) and the generation mix of electricity (`gen_mix`, percent). The energy for water returned by the water module was entered as the demand of one sector of the energy module (`demand`, GJ), and the pumps of the food module were set to solar, so that the energy for water and its carbon are counted once.

## Units

Quantities carry their unit in the field name: metric tons (t), hectares (ha), cubic meters (m3), gigajoules (GJ), kilojoules (kJ), kilocalories (kcal), US dollars (USD) and metric tons of CO2 (t). Mixes are percentages that total 100.

## Reproducing the results

The scripts need Python 3.8 or later with the packages listed in `requirements.txt` (`pip install -r requirements.txt`). They are run from the root of the repository in this order:

```
python code/iwms_tidy.py data/sources/USDA_NASS_IWMS_2023_csv/unzipped/fris_all_tables.csv data/case/iwms_2023_selected_tables.csv 7,8,9,12,13,14,15,16,17,18,39,40
python code/build_dataset.py
python code/verify_run.py
python code/analysis.py
python code/analysis_extra.py
python code/figures.py
python code/si_plots.py
```

The first two commands rebuild the dataset and the entries from the source files. `verify_run.py` recalculates every quantity of the four scenarios from the recorded entries and compares it with the value reported by the tool: 196 quantities are compared, and the largest relative difference is 7.4e-16, which corresponds to the rounding of floating-point arithmetic. `analysis.py` and `analysis_extra.py` rewrite the result files, and the last two commands draw the figures of the article and of its supplementary material into the folder `figures`.

## Sources

The files in `data/sources` were published by the U.S. Department of Agriculture and the U.S. Energy Information Administration and are reproduced unchanged. The printed reports and the sources that were only consulted are not redistributed; `data/case/provenance.md` gives the address and the SHA-256 value of every file.

## License and citation

The data and the scripts are released under the Creative Commons Attribution 4.0 International license (CC BY 4.0). The files in `data/sources` are works of agencies of the United States government and remain in the public domain. Please cite this repository by its DOI together with the article.
