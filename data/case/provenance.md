# Provenance of the United States dataset

This file lists every source file of the dataset, the publication to which it belongs, the address from which it was retrieved and its SHA-256 value, and it marks the files that `code/build_dataset.py` reads when it assembles `data/case/us_case_dataset.json`. The citations refer to the reference lists of the article and of its supplementary material.

The repository holds the source files that the scripts read and the pages from which values were typed; they are listed with their SHA-256 values in `data/sources/MANIFEST.csv`. The other files named below (the printed reports, the archives from which single files were taken and the sources that were only consulted) are not redistributed here; they can be retrieved from the addresses given and compared with the SHA-256 values of this file.

Files with the extension `.txt` beside a PDF file are text extracts made on this computer with `pdftotext -layout`, files named `*_converted.xlsx` are copies of legacy `.xls` workbooks saved with Microsoft Excel so that they can be read with openpyxl, and folders named `unzipped` hold the unpacked content of the archive beside them. None of these derived files was edited.

## USDA_ERS_Baseline_Database_2034

- Publication: Agricultural Baseline Database, USDA Agricultural Projections to 2034
- Publisher: U.S. Department of Agriculture, Economic Research Service
- Published at: https://www.ers.usda.gov/data-products/agricultural-baseline-database/
- Cited as: USDA-ERS (2026); USDA (2025)
- Use in this study: Balance, harvested area, farm price and variable cost of the five crops in the marketing year 2023/24; population of 2023.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `usda-agricultural-baseline-projections-to-2034.zip` | https://www.ers.usda.gov/media/7012/usda-agricultural-baseline-projections-to-2034.zip?v=19822 | 2026-12-18 | 2886982 | `eccedf5ab6a491c669a291a7a011d41ffbdb045cf74081d24aee54d510ef30ab` |

The archive is unpacked in `unzipped` (32 files).

Read by `build_dataset.py`:

- `unzipped/Projections2025.csv` (239435 bytes, SHA-256 `1bc8e71af1931d4103a67af21ad0b95e88376444640eba9c9f8370fb1dcddd54`)
- `unzipped/U.S. Macroeoconomic Assumptions to 2034.xlsx` (19155 bytes, SHA-256 `fcdb95e41a428faa67342cf7df8d8453434d716625494271380032bc4e102fe5`)

## USDA_ERS_Baseline_Database_2035

- Publication: Agricultural Baseline Database, USDA Agricultural Projections to 2035
- Publisher: U.S. Department of Agriculture, Economic Research Service
- Published at: https://www.ers.usda.gov/data-products/agricultural-baseline-database/
- Cited as: USDA-ERS (2026); USDA (2026)
- Use in this study: Balance, harvested area, farm price and variable cost of the five crops in the marketing year 2035/36; population of 2035.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `usda-agricultural-baseline-projections-to-2035.zip` | https://www.ers.usda.gov/media/5014/usda-agricultural-baseline-projections-to-2035.zip?v=57295 | 2026-12-18 | 2098938 | `bca2a308d21804fdaf10e78fb32981e32661a341dd04643262ad7363b0cb4adf` |

The archive is unpacked in `unzipped` (20 files).

Read by `build_dataset.py`:

- `unzipped/Projections2026.csv` (239500 bytes, SHA-256 `7bf257c33236186f7ec5ef6c177024bf489d40b744d0a2403d30af9eae88a4c4`)
- `unzipped/U.S. Macroeoconomic Assumptions to 2035.xlsx` (18965 bytes, SHA-256 `d92da9b003cd7c4a49176dab3998744477de9190dce5f804b6d3a84e2c28880d`)

## USDA_OCE_Projections_to_2034

- Publication: USDA Agricultural Projections to 2034, Long-Term Projections Report OCE-2025-1
- Publisher: U.S. Department of Agriculture, Office of the Chief Economist, World Agricultural Outlook Board
- Published at: https://www.usda.gov/about-usda/general-information/staff-offices/office-chief-economist/commodity-markets/baseline-projections
- Cited as: USDA (2025)
- Use in this study: Report that documents the projections of the database; read for the definitions of the balance items.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `OCE-2025-1.pdf` | https://ers.usda.gov/sites/default/files/_laserfiche/outlooks/110966/OCE-2025-1.pdf | 2026-12-18 | 2681541 | `d55c873f77b2e735d73771e765313660dbcd49b92528cb2bf94c0de20722d8e8` |
| `OCE-2025-1.txt` | text extract of the PDF file of the same name | 2026-12-18 | 425604 | `456f834a8bd6f3291df03801fa6289e099a529653f81ee4b4c3c460de9d70db4` |

## USDA_OCE_Projections_to_2035

- Publication: USDA Agricultural Projections to 2035, Long-Term Projections Report OCE-2026-1
- Publisher: U.S. Department of Agriculture, Office of the Chief Economist, World Agricultural Outlook Board
- Published at: https://www.usda.gov/about-usda/general-information/staff-offices/office-chief-economist/commodity-markets/baseline-projections
- Cited as: USDA (2026)
- Use in this study: Report that documents the projections of the database; read for the definitions of the balance items.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `OCE-2026-1.pdf` | https://ageconsearch.umn.edu/record/393820/files/OCE-2026-1.pdf | 2026-12-18 | 1927842 | `35d633bad208d07eeefc8a78293b02364484add41ef2810b37b74fab19aeb217` |
| `OCE-2026-1.txt` | text extract of the PDF file of the same name | 2026-12-18 | 237418 | `d70be3aee90eb059ca730609d3bfa039122895edb4c5741db1506836bc4b01d5` |

## USDA_NASS_IWMS_2023

- Publication: 2023 Irrigation and Water Management Survey, 2022 Census of Agriculture, vol. 3, Special Studies, Part 1 (AC-22-SS-1)
- Publisher: U.S. Department of Agriculture, National Agricultural Statistics Service
- Published at: https://www.nass.usda.gov/Publications/AgCensus/2022/Online_Resources/Farm_and_Ranch_Irrigation_Survey/
- Cited as: USDA-NASS (2024b)
- Use in this study: Printed report of the survey; read for the definitions of the tables and to confirm the values of the table files.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `iwms.pdf` | https://www.nass.usda.gov/sites/default/files/publications/agcensus/2022/Online_Resources/Farm_and_Ranch_Irrigation_Survey/iwms.pdf | 2026-12-18 | 28740263 | `350a516625db2eccc8870fff64730abad9bca2cda00afb6dcc03a705ef1fa3f2` |
| `iwms.txt` | text extract of the PDF file of the same name | 2026-12-18 | 3977390 | `6c1086e103479461dacbd23c66386b574183b17d679b4dcbe006f9b6b2c03df0` |

## USDA_NASS_IWMS_2023_csv

- Publication: 2023 Irrigation and Water Management Survey, table files
- Publisher: U.S. Department of Agriculture, National Agricultural Statistics Service
- Published at: https://www.nass.usda.gov/Publications/AgCensus/2022/Online_Resources/Farm_and_Ranch_Irrigation_Survey/
- Cited as: USDA-NASS (2024b)
- Use in this study: Water applied by source (Table 7), expenses for pumping by energy source (Table 16), irrigated area and water applied by crop (Table 39) and source of the water by crop (Table 40), by state, for 2023 and, as a check of the method, for 2018; tidy copy in data/case/iwms_2023_selected_tables.csv, written by code/iwms_tidy.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `iwms_csv.zip` | https://www.nass.usda.gov/sites/default/files/publications/agcensus/2022/Online_Resources/Farm_and_Ranch_Irrigation_Survey/iwms_csv.zip | 2026-12-18 | 905552 | `7fa39b09b7723b5caa5c7e216b41542bdc2c2d2162c10ca54e8c8dfe175f60c0` |

The archive is unpacked in `unzipped` (228 files).

## USDA_NASS_Census_2022_US_tables

- Publication: 2022 Census of Agriculture, United States Summary and State Data, vol. 1, Chapter 1, Tables 32 to 35 and 47
- Publisher: U.S. Department of Agriculture, National Agricultural Statistics Service
- Published at: https://www.nass.usda.gov/Publications/AgCensus/2022/Full_Report/Volume_1,_Chapter_1_US/
- Cited as: USDA-NASS (2024a)
- Use in this study: Harvested and irrigated acres of each crop (Table 35) and cropland by tillage practice (Table 47); the values are typed in data/case/transcribed_inputs.json.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `st99_1_032_034.pdf` | https://www.nass.usda.gov/sites/default/files/publications/agcensus/2022/Full_Report/Volume_1,_Chapter_1_US/st99_1_032_034.pdf | 2026-12-18 | 86675 | `c3e56675a8048081516fd5b66cd4e915acb6af329a37a567d28400892874a3b3` |
| `st99_1_032_034.txt` | text extract of the PDF file of the same name | 2026-12-18 | 16593 | `5af1b8cd821de293e72e2cef84d41061788f6bfa6f7bcd40c0ee3de81f437a0e` |
| `st99_1_035_035.pdf` | https://www.nass.usda.gov/sites/default/files/publications/agcensus/2022/Full_Report/Volume_1,_Chapter_1_US/st99_1_035_035.pdf | 2026-12-18 | 173016 | `fcbc6b4d8fe6f2a49c0835cd4dbe5bc3612922947a683ae34da123c243f8a5d0` |
| `st99_1_035_035.txt` | text extract of the PDF file of the same name | 2026-12-18 | 128984 | `043d5ab7b661ef2826c929afa6ac49fc6310665c237d446d2f13d680e169ff9b` |
| `st99_1_047_047.pdf` | https://www.nass.usda.gov/sites/default/files/publications/agcensus/2022/Full_Report/Volume_1,_Chapter_1_US/st99_1_047_047.pdf | 2026-12-18 | 83834 | `8f264ed6ea07560c67c5d6c524633e618da75c95767d45f95bb8dfe23de44896` |
| `st99_1_047_047.txt` | text extract of the PDF file of the same name | 2026-12-18 | 15078 | `9791be0a32730f3ddd695557193b73a1e6f5adb5bfad157336b0217c13a8f9da` |

## USDA_NASS_Chemical_Use_highlights

- Publication: Agricultural Chemical Use Program, highlight sheets of the field crop surveys of 2021 to 2024
- Publisher: U.S. Department of Agriculture, National Agricultural Statistics Service
- Published at: https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Chemical_Use/
- Cited as: USDA-NASS (2022a, 2022b, 2023, 2024c, 2025)
- Use in this study: Share of planted acres treated and average rate of nitrogen, phosphate and potash; the values are typed in data/case/transcribed_inputs.json. The sheet for cotton was consulted and is not used, because cotton is not one of the five crops.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `corn_2021.pdf` | https://www.nass.usda.gov/sites/default/files/Surveys/Guide_to_NASS_Surveys/Chemical_Use/2021_Field_Crops/chemhighlights-corn.pdf | 2026-12-18 | 1063039 | `aff260380938f10dca75ace63576c8fbef15f28d3b9f3dae3713d31d0b3aa5c3` |
| `corn_2021.txt` | text extract of the PDF file of the same name | 2026-12-18 | 12969 | `2fd50fb4d0a8c0cb2ed58e170b159f652a6c8d3d48b289c866e6ec6ebf24d250` |
| `cotton_2021.pdf` | https://www.nass.usda.gov/sites/default/files/Surveys/Guide_to_NASS_Surveys/Chemical_Use/2021_Field_Crops/chemhighlights-cotton.pdf | 2026-12-18 | 600767 | `977e2d53ad5eb579953f8763e28f71359523ec9eb3a629ff5439e7109260fdae` |
| `cotton_2021.txt` | text extract of the PDF file of the same name | 2026-12-18 | 12078 | `5fca7c6ad0275b3d92f7e8ae809673a6877396adcadb5b87b7751f6f1c975103` |
| `rice_2021.pdf` | https://www.nass.usda.gov/sites/default/files/Surveys/Guide_to_NASS_Surveys/Chemical_Use/2021_Field_Crops/chemhighlights-rice.pdf | 2026-12-18 | 816536 | `0a7085ad68fd69f019b3ce57bb7d891c04804211d8d1d3ec255a5acdf31abf7d` |
| `rice_2021.txt` | text extract of the PDF file of the same name | 2026-12-18 | 10973 | `84c747338d3b845ef5b7a670616c567b457806ea5f22b6cc85dfbcc2ba5ec604` |
| `sorghum_2024.pdf` | https://www.nass.usda.gov/sites/default/files/Surveys/Guide_to_NASS_Surveys/Chemical_Use/2024_Sorghum_Wheat/ChemHighlights-Sorghum-2024.pdf | 2026-12-18 | 378728 | `dc87600355fc54a7b139c393bb465851dfff3489a10f970fdec485f4b7ebd689` |
| `sorghum_2024.txt` | text extract of the PDF file of the same name | 2026-12-18 | 11144 | `f6ad5465a1d6916ba935d66e9fe0da491b05dc5f93d3c28981e44d2f15f63f9a` |
| `soybeans_2023.pdf` | https://www.nass.usda.gov/sites/default/files/Surveys/Guide_to_NASS_Surveys/Chemical_Use/2023_Barley_Oats_Peanuts_Soybeans/ChemHighlights-Soybeans-2023.pdf | 2026-12-18 | 874191 | `cbfd526bac0cfc73c8f50b89350e27305ea43aacbd91cee8ca909c00b2597337` |
| `soybeans_2023.txt` | text extract of the PDF file of the same name | 2026-12-18 | 12771 | `a1fd684bb0faede4033a9939ab0c79be55dd50b730ecbf56f3e181b694f64682` |
| `wheat_2022.pdf` | https://www.nass.usda.gov/sites/default/files/Surveys/Guide_to_NASS_Surveys/Chemical_Use/2022_Potatoes_Wheat/ChemHighlights-Wheat_FINAL.pdf | 2026-12-18 | 619907 | `e38c139ffbceeaf6fe7172742e668bf8acd374140e3265e1786b825dcb19418d` |
| `wheat_2022.txt` | text extract of the PDF file of the same name | 2026-12-18 | 14479 | `8952cadedaf5ce86f788dbda94683f0506f58619cbe30a8b9315edb8bb19db7a` |

## USDA_FoodData_Central

- Publication: FoodData Central, SR Legacy foods
- Publisher: U.S. Department of Agriculture, Agricultural Research Service
- Published at: https://fdc.nal.usda.gov/
- Cited as: USDA-ARS (2019)
- Use in this study: Dietary energy, protein, fat, carbohydrate, fiber, sugars and water per 100 g of each crop.
- Retrieval: Each file is the record returned by the search service of FoodData Central (https://api.nal.usda.gov/fdc/v1/foods/search, data type SR Legacy) for the description of the food, retrieved with the public demonstration key of the service.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `corn.json` | search for "Corn grain, yellow" (FDC ID 170288) | 2026-12-18 | 52380 | `ddf466b130f4f7e056c43947d974ef456967a01786cdc107494207c933ccaf5e` |
| `rice_white.json` | search for "Rice, white, long-grain, regular, raw, unenriched" (FDC ID 169756) | 2026-12-18 | 59294 | `ececb62e9960b8911f4bba8856f76a2f900976de44bc232659953ad76b7ada2a` |
| `sorghum.json` | search for "Sorghum grain" (FDC ID 169716) | 2026-12-18 | 67048 | `932a07973faaa25af69abc2b2d98e99dce061bab1206cd79b2a63fbe8c573d8b` |
| `soybeans.json` | search for "Soybeans, mature seeds, raw" (FDC ID 174270) | 2026-12-18 | 61627 | `585c1c3ff77224d0e060d9b67159e3bfa0505d1e01958fd9c8131fa28cf5cc9d` |
| `wheat_hrs.json` | search for "Wheat, hard red spring" (FDC ID 168889) | 2026-12-18 | 59912 | `3cca050bd49ca19c4e50dac0c2ad5d5a8c89effdd7ce77bca5a58ab32f017c22` |
| `wheat_hrw.json` | search for "Wheat, hard red winter" (FDC ID 168890) | 2026-12-18 | 59184 | `61d24edd54007e9ec157c0f78a4756b2362a1a48f268dbe1b0458f89c7b1e45d` |
| `wheat_srw.json` | search for "Wheat, soft red winter" (FDC ID 168891) | 2026-12-18 | 42289 | `e11b0427ab3a2a7215001cdc43abf2ad8c9143dbba92106da43139e22e3aaa5a` |

Read by `build_dataset.py`:

- `corn.json` (52380 bytes, SHA-256 `ddf466b130f4f7e056c43947d974ef456967a01786cdc107494207c933ccaf5e`)
- `rice_white.json` (59294 bytes, SHA-256 `ececb62e9960b8911f4bba8856f76a2f900976de44bc232659953ad76b7ada2a`)
- `sorghum.json` (67048 bytes, SHA-256 `932a07973faaa25af69abc2b2d98e99dce061bab1206cd79b2a63fbe8c573d8b`)
- `soybeans.json` (61627 bytes, SHA-256 `585c1c3ff77224d0e060d9b67159e3bfa0505d1e01958fd9c8131fa28cf5cc9d`)
- `wheat_hrw.json` (59184 bytes, SHA-256 `61d24edd54007e9ec157c0f78a4756b2362a1a48f268dbe1b0458f89c7b1e45d`)

## FieldToMarket_National_Indicators_Report_2021

- Publication: Environmental Outcomes from On-Farm Agricultural Production in the United States, fourth edition (National Indicators Report 2021)
- Publisher: Field to Market: The Alliance for Sustainable Agriculture
- Published at: https://fieldtomarket.org/national-indicators-report
- Cited as: Field to Market (2021); West and Marland (2002)
- Use in this study: Appendix A, Table A.3: carbon emission of machinery operation by tillage system from West and Marland (2002), and the assumptions for sorghum and rice; the values are typed in data/case/transcribed_inputs.json.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `National-Indicators-Report_2021.pdf` | https://fieldtomarket.org/sites/default/files/2026-05/National-Indicators-Report_FINAL_Field-to-Market_2021-.pdf | 2026-12-18 | 12165116 | `4a46397d949d46f15ef91bbf290164c582a0c54809373df48b27915eb3cc7ee7` |
| `National-Indicators-Report_2021.txt` | text extract of the PDF file of the same name | 2026-12-18 | 488926 | `f40c274d50a895cdb7299f3c9257cb6f72ae6532e6955a686233e727f8d9f464` |

## USGS_SIR_2013_5079_Konikow

- Publication: Groundwater Depletion in the United States (1900-2008), Scientific Investigations Report 2013-5079
- Publisher: U.S. Geological Survey
- Published at: https://doi.org/10.3133/sir20135079
- Cited as: Konikow (2013)
- Use in this study: Table 2: average rate of groundwater depletion of 2001 to 2008; the value is typed in data/case/transcribed_inputs.json.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `SIR2013-5079.pdf` | https://pubs.usgs.gov/sir/2013/5079/SIR2013-5079.pdf | 2026-12-18 | 5466369 | `6b4c081608d4d47c0aadeff39fc8355d7b067399a0429d3f3026f3939382d3e1` |
| `SIR2013-5079.txt` | text extract of the PDF file of the same name | 2026-12-18 | 443813 | `9641fde0ce1f0c0f67a82992566526dbcce86a72e0c53ac668b650d90c01b4b6` |

## EIA_SEDS_prices

- Publication: State Energy Data System (SEDS): 1960-2024, prices, all states
- Publisher: U.S. Energy Information Administration
- Published at: https://www.eia.gov/state/seds/
- Cited as: EIA (2026c)
- Use in this study: Prices of electricity, natural gas, liquefied petroleum gas, distillate fuel oil and motor gasoline by state in 2023 and 2018, with which the pumping expenses are converted to energy.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `pr_all.csv` | https://www.eia.gov/state/seds/sep_prices/total/csv/pr_all.csv | 2026-12-18 | 2060495 | `c80d9bca62b347514f43ca577f722d38988874e3db34bfce178bb45aef23ab78` |

Read by `build_dataset.py`:

- `pr_all.csv` (2060495 bytes, SHA-256 `c80d9bca62b347514f43ca577f722d38988874e3db34bfce178bb45aef23ab78`)

## EIA_Electric_Power_Annual

- Publication: Electric Power Annual 2025, Tables 3.1.A and 3.1.B (net generation by energy source, 2015 to 2025)
- Publisher: U.S. Energy Information Administration
- Published at: https://www.eia.gov/electricity/annual/
- Cited as: EIA (2026b)
- Use in this study: Net generation by energy source in 2023; the annual totals are typed in data/case/transcribed_inputs.json, and build_dataset.py confirms that every typed value is present in the row of 2023 of the two workbooks.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `epa_03_01_a.xlsx` | https://www.eia.gov/electricity/annual/xls/epa_03_01_a.xlsx | 2026-12-18 | 18211 | `65bcbd0a41a465c76a119560642f5e02e41ef5558202e1c7e63ece4fb1c9c355` |
| `epa_03_01_b.xlsx` | https://www.eia.gov/electricity/annual/xls/epa_03_01_b.xlsx | 2026-12-18 | 17071 | `74e239a29bc826afeae6e84ccc31a741c0c353f6e34772341041ade5477b6744` |

Read by `build_dataset.py`:

- `epa_03_01_a.xlsx` (18211 bytes, SHA-256 `65bcbd0a41a465c76a119560642f5e02e41ef5558202e1c7e63ece4fb1c9c355`)
- `epa_03_01_b.xlsx` (17071 bytes, SHA-256 `74e239a29bc826afeae6e84ccc31a741c0c353f6e34772341041ade5477b6744`)

## EIA_AEO2026_tables_8_16

- Publication: Annual Energy Outlook 2026, Counterfactual Baseline case (scenario cb2026), Tables 8 and 16
- Publisher: U.S. Energy Information Administration
- Published at: https://www.eia.gov/outlooks/aeo/
- Cited as: EIA (2026a)
- Use in this study: Projected electricity generation by energy source in 2035.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `aeotab16.xlsx` | https://www.eia.gov/outlooks/aeo/excel/aeotab16.xlsx | 2026-12-18 | 21984 | `6367977ca296f3a3f90c8b5b0d23d4a00acbc099cbed9ed6750846bb5ac87e62` |
| `aeotab8.xlsx` | https://www.eia.gov/outlooks/aeo/excel/aeotab8.xlsx | 2026-12-18 | 28739 | `be1418a11ad0e5882f0210b7932695b3dc0be0b6b27f0dcc88ce8198052ca976` |

Read by `build_dataset.py`:

- `aeotab16.xlsx` (21984 bytes, SHA-256 `6367977ca296f3a3f90c8b5b0d23d4a00acbc099cbed9ed6750846bb5ac87e62`)
- `aeotab8.xlsx` (28739 bytes, SHA-256 `be1418a11ad0e5882f0210b7932695b3dc0be0b6b27f0dcc88ce8198052ca976`)

## EIA_EPA_price_by_sector

- Publication: Electric Power Annual 2025, Table 2.4 (average price of electricity to ultimate customers by end-use sector)
- Publisher: U.S. Energy Information Administration
- Published at: https://www.eia.gov/electricity/annual/
- Use in this study: Consulted for the level of the national electricity prices by sector; not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `epa_02_04.xlsx` | https://www.eia.gov/electricity/annual/xls/epa_02_04.xlsx | 2026-12-18 | 14162 | `f45e057fe535e9145341da9ce69ea47565494ca6a9dbbadf0e88d759c0ff12e1` |

## EIA_natural_gas_prices

- Publication: Natural gas prices, United States, annual
- Publisher: U.S. Energy Information Administration
- Published at: https://www.eia.gov/dnav/ng/ng_pri_sum_dcu_nus_a.htm
- Use in this study: Consulted for the level of the national natural gas prices; not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `NG_PRI_SUM_DCU_NUS_A.xls` | https://www.eia.gov/dnav/ng/xls/NG_PRI_SUM_DCU_NUS_A.xls | 2026-12-18 | 40448 | `42da12d04d02872e48bb4717997ec0f9d73a7aa718f1292dc7b1a2ef79438c39` |
| `NG_PRI_SUM_DCU_NUS_A_converted.xlsx` | copy of the `.xls` workbook of the same name | 2026-12-18 | 18923 | `16914c9a05a665dec27e66af386f2d0d23cea9fe9695585fa57ed751e4122ce8` |

## EIA_gasoline_diesel_retail_prices

- Publication: Gasoline and diesel fuel retail prices, United States, annual
- Publisher: U.S. Energy Information Administration
- Published at: https://www.eia.gov/dnav/pet/pet_pri_gnd_dcus_nus_a.htm
- Use in this study: Consulted for the level of the national fuel prices; not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `PET_PRI_GND_DCUS_NUS_A.xls` | https://www.eia.gov/dnav/pet/xls/PET_PRI_GND_DCUS_NUS_A.xls | 2026-12-18 | 37888 | `fe633267a2ba7ef49d0638a9def447f30dbddc9224e4aa3b5024b23479010e6e` |
| `PET_PRI_GND_DCUS_NUS_A_converted.xlsx` | copy of the `.xls` workbook of the same name | 2026-12-18 | 16296 | `0631f13cd0058020bf9e568e748118b0019dd97f63129bdc7d5e563f177feace` |

## USDA_ERS_Fertilizer_Use_and_Price

- Publication: Fertilizer Use and Price, all tables in a single workbook
- Publisher: U.S. Department of Agriculture, Economic Research Service
- Published at: https://www.ers.usda.gov/data-products/fertilizer-use-and-price
- Use in this study: Consulted as a second source of fertilizer rates, whose series end before the survey years used here; not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `all-fertilizer-use-and-price-tables-in-a-single-workbook.xls` | https://www.ers.usda.gov/media/5291/all-fertilizer-use-and-price-tables-in-a-single-workbook.xls?v=72392 | 2026-12-18 | 804352 | `6cc853bded0e533cc79303eab301e4db0f4ba026115f084f5d4c5f674509e078` |
| `all-fertilizer-use-and-price-tables-in-a-single-workbook_converted.xlsx` | copy of the `.xls` workbook of the same name | 2026-12-18 | 352715 | `13ef4a41cb50a8f0b09bd8db78ba77cca7af0888de749862b5563cd5b39bc61f` |

## USDA_FAS_PSD_grains

- Publication: Production, Supply and Distribution (PSD) Online, grains and pulses
- Publisher: U.S. Department of Agriculture, Foreign Agricultural Service
- Published at: https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads
- Use in this study: Consulted as a second source of the commodity balances; not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `psd_grains_pulses_csv.zip` | https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip | 2026-12-18 | 2874109 | `cf7d44ea59f618f3175456e4be22c4255c682095cd65ef380055b667a7dab500` |

The archive is unpacked in `unzipped` (1 files).

## USDA_FAS_PSD_oilseeds

- Publication: Production, Supply and Distribution (PSD) Online, oilseeds
- Publisher: U.S. Department of Agriculture, Foreign Agricultural Service
- Published at: https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads
- Use in this study: Consulted as a second source of the commodity balances; not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `psd_oilseeds_csv.zip` | https://apps.fas.usda.gov/psdonline/downloads/psd_oilseeds_csv.zip | 2026-12-18 | 3845985 | `4f3a1e2f65098632ccbc758727631b61cefa934638e0c53bf5b382945b44d27f` |

The archive is unpacked in `unzipped` (1 files).

## USDA_FAS_PSD_cotton

- Publication: Production, Supply and Distribution (PSD) Online, cotton
- Publisher: U.S. Department of Agriculture, Foreign Agricultural Service
- Published at: https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads
- Use in this study: Consulted while the crops were selected; cotton is not one of the five crops, and the file is not read by build_dataset.py.

| File | Retrieved from | Date | Bytes | SHA-256 |
|---|---|---|---:|---|
| `psd_cotton_csv.zip` | https://apps.fas.usda.gov/psdonline/downloads/psd_cotton_csv.zip | 2026-12-18 | 477350 | `990045293573e3395c655546348acf7dbe47519bf4e7ff3761bb233a08897785` |

The archive is unpacked in `unzipped` (1 files).

## Values typed from published tables

`data/case/transcribed_inputs.json` holds the values that were read from tables published as PDF pages or summary sheets and typed by hand: the harvested and irrigated acres of Table 35 and the tillage areas of Table 47 of the 2022 Census of Agriculture, the fertilizer shares and rates of the chemical use highlight sheets, the machinery carbon of Table A.3 of Field to Market (2021), the depletion rate of Table 2 of Konikow (2013) and the annual generation of 2023 of Tables 3.1.A and 3.1.B of the Electric Power Annual. Each entry of the file names the folder that holds the page.

- `data/case/iwms_2023_selected_tables.csv` (6059553 bytes, SHA-256 `0814a0c2a4e3ce3a1cbe1da6924df33753f3e7d23531ff1a1a7e690c35b906f8`), read by `build_dataset.py`
- `data/case/transcribed_inputs.json` (4116 bytes, SHA-256 `6da78979e29e35fd4276d46904b436986e2699aa3b14a73d1da2577d63e9d522`), read by `build_dataset.py`

## Files written from these sources

| File | Written by | Content |
|---|---|---|
| `data/case/iwms_2023_selected_tables.csv` | `code/iwms_tidy.py` | Tables of the irrigation survey used in the study, in one tidy file |
| `data/case/us_case_dataset.json` | `code/build_dataset.py` | Derived dataset with units and the list of the source files read |
| `data/case/us_state_pumping.csv` | `code/build_dataset.py` | Pumping energy and energy intensity by state |
| `tool_runs/us_inputs.json` | `code/build_dataset.py` | Entries made in the tool: region data of the fifteen crop records and settings of the four scenarios |
