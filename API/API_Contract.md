# AirAware prediction API (local hackathon demo)

## Endpoint

`POST http://127.0.0.1:8000/predict` (host laptop only; no public endpoint is active)

The API runs on the laptop that starts `start_api.ps1`. For the teammate's laptop to reach it, both laptops must be on the same private network, the host laptop must remain on, and its firewall must allow inbound TCP port 8000. A `127.0.0.1` or `localhost` URL only works on the host laptop. This is a LAN demo service, not an internet-hosted deployment.

## Authentication

The launcher generates an API key. Send it in this header:

`X-API-Key: <key printed by start_api.ps1>`

The key is not stored in this folder; save it before closing the launch window. Restarting the API generates a new key unless one is passed with `-ApiKey`.

## Request

All six values are required JSON numbers. Feature order expected by the saved model is PM2.5, PM10, NO2, SO2, CO, O3. The API field for PM2.5 is `PM2_5`.

```json
{
  "PM2_5": 65,
  "PM10": 110,
  "NO2": 25,
  "SO2": 12,
  "CO": 0.8,
  "O3": 30
}
```

These values illustrate the request shape only; they are not a checked prediction example. Send pollutant values with the same units and conventions used by `city_day.csv`.

## Response

```json
{
  "predicted_AQI": 135.429087
}
```

The value above is the output observed from the local API for `example_request.json` during a smoke check. It is an example output, not a same-row parity result against AI Studio's full-data production model. The API returns a numeric prediction from the saved 100-tree Random Forest. It does not currently return an AQI category or health recommendation.

## Other routes

- `GET /health` returns service status and the loaded tree count.
- `GET /` returns a brief service description.

## Error responses

- `400` malformed JSON, missing fields, non-numeric values, or non-finite values.
- `401` missing or invalid API key.
- `404` unknown route.
- `500` prediction failure.

## Model provenance and limits

The service loads `RapidMiner/AirAware_Random_Forest_Production_Model.rmmodel`, a copy of the fitted production model stored by AI Studio. The adapter evaluates the serialized regression tree splits directly in Python's standard library; it does not retrain a model. The evaluator matched AI Studio's saved 100-tree validation model for all 6,404 saved validation rows (maximum absolute difference below 4e-13). That validation model is different from the full-data production model, so this result verifies the evaluator implementation but is not a same-row parity check of the production model. A local health check and one illustrative authenticated prediction succeeded; the sample output was 135.429087 for the example inputs above. No public tunnel URL is active because downloading the tunnel executable failed with a network authentication error. The API was stopped after the local check.
