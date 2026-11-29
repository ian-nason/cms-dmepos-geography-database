# CMS DMEPOS Geography and Service — CY2014–2024

Complete official CMS public Geography and Service CSVs for **2014 through 2024**, frozen November 29, 2026: **453,689 stored rows in 11 annual tables**. CY2024 contains **40,440 rows**. One union view, `geography_and_service`, exposes all 11 years. This is the first scoped DMEPOS installment, not the entire DMEPOS collection.

These Original Medicare Part B fee-for-service aggregates describe DMEPOS ordered by referring providers. They exclude Medicare Advantage. Geography is the referring provider's state, not necessarily the supplier or beneficiary residence. Each annual row is a geography level/code × HCPCS code × rental indicator. National and State rows overlap: select a level before analysis. Do not treat row totals or sums of beneficiary/provider counts as unique people.

## Query with released clients

Python 0.1.7 (`pip install datapond`) and R 0.1.1 (`install.packages("datapond")`) support the catalog identifier `cms-dmepos-geography` once its catalog release is published.

```python
import datapond
con = datapond.connect('cms-dmepos-geography')
try:
    con.execute("SET threads=1; SET memory_limit='128MiB'; SET max_temp_directory_size='0B'")
    print(con.execute("SELECT Rfrg_Prvdr_Geo_Desc, HCPCS_Cd, Suplr_Rentl_Ind, Tot_Suplr_Benes, Tot_Suplr_Srvcs FROM geography_and_service_2024 WHERE Rfrg_Prvdr_Geo_Lvl='State' AND Rfrg_Prvdr_Geo_Cd='01' ORDER BY HCPCS_Cd, Suplr_Rentl_Ind LIMIT 5").fetchall())
finally:
    con.close()
```

```r
library(datapond)
con <- dp_connect("cms-dmepos-geography")
tryCatch({
  DBI::dbExecute(con, "SET threads=1")
  DBI::dbExecute(con, "SET memory_limit='128MiB'")
  DBI::dbExecute(con, "SET max_temp_directory_size='0B'")
  print(DBI::dbGetQuery(con, "SELECT Rfrg_Prvdr_Geo_Desc, HCPCS_Cd, Suplr_Rentl_Ind, Tot_Suplr_Benes, Tot_Suplr_Srvcs FROM geography_and_service_2024 WHERE Rfrg_Prvdr_Geo_Lvl='State' AND Rfrg_Prvdr_Geo_Cd='01' ORDER BY HCPCS_Cd, Suplr_Rentl_Ind LIMIT 5"))
}, finally = dp_disconnect(con))
```

The example reads five Alabama rows from 2024. A small result does not always mean a small remote scan. These settings bound DuckDB's buffer pool and disable spill, not total process memory. For local use, attach the downloaded `.duckdb` file read-only.

## Coverage and tables

| Calendar year | Physical table | Rows |
|---|---|---:|
| 2014 | `geography_and_service_2014` | 42,727 |
| 2015 | `geography_and_service_2015` | 42,372 |
| 2016 | `geography_and_service_2016` | 42,259 |
| 2017 | `geography_and_service_2017` | 42,127 |
| 2018 | `geography_and_service_2018` | 42,397 |
| 2019 | `geography_and_service_2019` | 42,198 |
| 2020 | `geography_and_service_2020` | 41,098 |
| 2021 | `geography_and_service_2021` | 40,267 |
| 2022 | `geography_and_service_2022` | 39,129 |
| 2023 | `geography_and_service_2023` | 38,675 |
| 2024 | `geography_and_service_2024` | 40,440 |

`source_year` and `source_dataset_id` record the edition. Source columns remain **VARCHAR**, preserving leading-zero geography codes, decimal precision and empty strings. Explicitly cast measures for arithmetic. Do not replace suppressed or empty values with zero. The 2024 source has 4,996 blank `Tot_Suplr_Benes` cells; CMS's dictionary suppresses beneficiary counts below 11. Whole-file preservation does not imply unsuppressed claims completeness.

CMS produces geography summaries separately from redacted provider-level detail. Do not reconstruct them by summing a supplier/referrer detail file or expect those totals to reconcile. Non-rental/rental, HCPCS definitions, geographic categories, service units and classification revisions matter across years. Services are not interchangeable units. Averages are per service, not total spending. National and state records, summary and detail families, and counts across years are not additive populations. Published charges can contain source outliers; no outlier deletion or imputation was applied.

The current source resources link a June 2025 methodology/dictionary even for the 2024 edition released July 2026. Both exact documents and hashes are retained; the document date is not the data year. [Official CMS landing page](https://data.cms.gov/provider-summary-by-type-of-service/medicare-durable-medical-equipment-devices-supplies/medicare-durable-medical-equipment-devices-supplies-by-geography-and-service).

## Provenance, validation and terms

`source-lock.json` contains every official source URL, API identifier, exact size, retrieval time and SHA256. `sources.zip` retains all 11 complete CSVs. `validation.json` records independent Python CSV parsing and full row-multiset equality against DuckDB for every year, current API counts, middle-file API samples, unique grain checks and preservation of blank strings. `_metadata`, `_columns` and `_source_receipts` support inspection; these technical tables and the union view are not added to the 453,689 source-row total.

[DICTIONARY.md](DICTIONARY.md) explains fields and units. CMS distributions identify [U.S. government works](https://www.usa.gov/government-works); retain CMS attribution and any third-party code-description notices. No blanket CC0 claim is made. Only already public aggregate data are included; no restricted claims or internal data were accessed.

The cloud build maintained the established 5 GiB disk reserve. Retained raw CSVs occupy 109,716,187 bytes; the initial database was 27,799,552 bytes. The earlier 31.62 GB estimate was a conservative all-five-family staging budget, **not an intrinsic requirement for each edition or this family**. `disk-observations.json` records sampled working space, not an exact filesystem high-water mark.

## Rebuild and remaining scope

Run `python build_database.py plan.json /new/staging/path --build` with duckdb 1.5.5 and requests. It retains sources/receipts, validates source sizes and counts, loads transactionally, refuses insufficient disk and never publishes automatically. Use the validation script with the same `build/` and `evidence/` layout recorded in the source package. Independently revalidate immutable sources and released-client access before a new catalog pin. Keep existing releases.

[BACKLOG.json](BACKLOG.json) retains the other **44** known utilization files and the broader DMEPOS work. Supplier/referrer summary and detail, market saturation, fee schedules/PEN/rural/CBA, supplier directories and competitive-bidding/program data are not included here. 2013 remains an unresolved historical download gap; 2025 market aggregates are not 2025 detailed utilization. No claim of all CMS DME data is made.

## Release artifacts

[Immutable database, original CSV archive and CMS documents](https://huggingface.co/datasets/Nason/cms-dmepos-geography-database/tree/a38890f3304e0e864b1148dcbe00960de0067356). The CSV archive is retained on Hugging Face; do not load the ZIP into Git. Run `python smoke_python.py live` or `Rscript smoke.R live` from this repository after catalog publication.
