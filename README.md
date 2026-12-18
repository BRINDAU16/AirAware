# AirAware – AQI estimation

College hackathon project for estimating Air Quality Index (AQI) from same-day pollutant measurements. This repository contains cleaned data exports, an Altair AI Studio process and saved Random Forest model, evaluation notes, and a small Python API adapter.

## Current status

- AQI estimation from PM2.5, PM10, NO2, SO2, CO, and O3; this is not future-day forecasting.
- Three-model comparison notes are included. AI Studio's saved view reported MAE and RMSE; R² was not available in the verified results. See `Results/Model_Comparison_Notes.md` for values and validation caveats.
- The local API smoke check succeeded. There is no live public endpoint or API key in this repository.
- The API interpreter matched the separate saved AI Studio validation model on its 6,404 recorded rows. The full-data production model has not had a same-row AI Studio parity check. Read `API/API_Contract.md` before integration.

## Repository contents

```text
AirAware/
├── API/
│   ├── airaware_api.py
│   ├── start_api.ps1
│   ├── stop_api.ps1
│   ├── API_Contract.md
│   ├── example_request.json
│   └── example_response.json
├── Dataset/
│   ├── city_day_cleaned.csv
│   └── city_day_complete_cases.csv
├── RapidMiner/
│   ├── AirAware_AQI_Prediction.rmp
│   └── AirAware_Random_Forest_Production_Model.rmmodel
└── Results/
    ├── Data_Findings.md
    ├── Model_Comparison.csv
    └── Model_Comparison_Notes.md
```

`city_day.csv` (the original download) is not included; download it from [Kaggle – Air Quality Data in India](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) if you need the source file. The included cleaned CSVs and findings are based on its `city_day.csv`.

## Run the local prediction API

Requires Python 3.9 or newer and PowerShell on Windows. Keep the folder structure above so the API can find the model.

```powershell
cd API
.\start_api.ps1
```

The script prints a newly generated API key. Keep it private and share it with the Mendix developer through a private channel. The service listens on port 8000. `http://127.0.0.1:8000` works only on the same computer. This project folder does not provide public hosting or a tunnel.

Stop it with:

```powershell
.\stop_api.ps1
```

See `API/API_Contract.md` for routes, JSON fields, authentication header, errors, and limitations. `example_response.json` records the output observed for `example_request.json` during the local smoke check; it is an example output, not an independently verified production-model benchmark.

## Open the RapidMiner process

Open `RapidMiner/AirAware_AQI_Prediction.rmp` in Altair AI Studio. Some process references use the original developer's AI Studio Local Repository, so a different computer may need to import the datasets and reconnect repository objects. The `.rmmodel` file is provided separately; the process does not bundle Local Repository contents.

## Data and model notes

- `city_day_cleaned.csv` excludes rows with missing AQI but preserves missing predictor values.
- `city_day_complete_cases.csv` also requires all six predictor values and contains fewer records; see `Results/Data_Findings.md` for counts and caveats.
- AQI is the target and is not an input. `AQI_Bucket` is derived from AQI and must not be used as a predictor.
- The current use case estimates AQI from supplied pollutant readings. It does not claim to forecast tomorrow's AQI.

## Sharing

This is a project handoff, not a production service. Do not commit generated logs, API keys, local PID files, or tunnel binaries. Create an API key only when starting the service.
