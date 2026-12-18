# AirAware dataset findings

Source: Kaggle Air Quality Data in India, `city_day.csv` (actual local CSV inspection).

## What the data contains

The source has 29,531 daily city records from 26 cities, spanning 2015-01-01 to 2020-07-01, across 16 columns. It includes pollutant measurements, AQI, and AQI_Bucket. The planned AQI estimator uses six pollutant predictors (PM2.5, PM10, NO2, SO2, CO, O3); AQI is the target. City and Date remain useful for grouping or charts but are not model inputs in the current Mendix contract. AQI_Bucket is derived from AQI and must not be an input.

## Data quality observed

- 4,681 rows (15.85%) have no AQI target. They were excluded from the target-present cleaned dataset, leaving 24,850 rows.
- Missingness is uneven across pollutants: PM10 has 11,140 missing entries (37.72%) in the original source; PM2.5 has 4,598 (15.57%); NO2 3,585 (12.14%); SO2 3,854 (13.05%); CO 2,059 (6.97%); O3 4,022 (13.62%).
- There were no exact duplicate rows and no duplicate City/Date pairs in the inspection.
- The observed AQI range was 13 to 2,049; 543 observations exceed 500. They were not automatically removed. Validate these extremes with domain/source context before any exclusion.

## Cleaning files

`Dataset/city_day_cleaned.csv` removes rows with missing AQI, keeps City/Date, the six planned predictors, and AQI, and preserves predictor missingness.

`Dataset/city_day_complete_cases.csv` additionally requires all six predictors to be present. It retains 16,010 rows (54.2% of original; 64.4% of target-present rows). This reduces missing-value handling needs but may bias the sample toward city/days with complete monitoring, so compare results cautiously and disclose the row loss.

## Interpretation limits

This is observational daily city data. A random split can put records from the same city and neighboring dates on both sides; if the goal is performance on future dates or unseen cities, use a chronological or grouped evaluation instead. The current hackathon target is AQI estimation from same-day supplied pollutant inputs, not future AQI forecasting.
