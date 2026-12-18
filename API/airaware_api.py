
"""AirAware API for same-day and next-day AQI prediction."""
from __future__ import annotations

import argparse
import hmac
import json
import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
MODEL_PATH = HERE.parent / "RapidMiner" / "AirAware_Random_Forest_Production_Model.rmmodel"

# Existing same-day Random Forest inputs
INPUT_KEYS = ("PM2_5", "PM10", "NO2", "SO2", "CO", "O3")
MODEL_ATTRIBUTES = ("PM2.5", "PM10", "NO2", "SO2", "CO", "O3")

# Separate next-day Linear Regression inputs
NEXT_DAY_INPUT_KEYS = (
    "PM2_5_prev_day",
    "PM10_prev_day",
    "NO2_prev_day",
    "SO2_prev_day",
    "CO_prev_day",
    "O3_prev_day",
)

# Coefficients from the saved next-day model descriptor
NEXT_DAY_COEFFICIENTS = (
    0.6520622877998512,
    0.48449952292548965,
    0.2274798810782042,
    0.5089764582769482,
    11.604585040900892,
    0.18926311317570768,
)
NEXT_DAY_INTERCEPT = 10.162932294513434

API_KEY = os.environ.get("AIRAWARE_API_KEY", "")


def load_model() -> list[dict[str, Any]]:
    payload = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
    columns = payload["headerExampleSet"]["columns"]
    names = [column["name"] for column in columns]
    if names != [*MODEL_ATTRIBUTES, "AQI"]:
        raise RuntimeError(f"Unexpected saved model input header: {names}")
    forest = payload["model"]["baseModels"]
    if not forest or any(
        tree.get("rm_object_type", "").endswith("RegressionTreeModel") is False
        for tree in forest
    ):
        raise RuntimeError("Saved model is not the expected regression forest")
    return forest


FOREST = load_model()


def validate_inputs(
    request: dict[str, Any],
    input_keys: tuple[str, ...],
) -> list[float]:
    missing = [key for key in input_keys if key not in request]
    if missing:
        raise ValueError("Missing required input(s): " + ", ".join(missing))

    values = []
    for key in input_keys:
        value = request[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{key} must be a number")
        if not math.isfinite(value):
            raise ValueError(f"{key} must be finite")
        values.append(float(value))
    return values


def tree_prediction(node: dict[str, Any], values: dict[str, float]) -> float:
    while node.get("children"):
        chosen = None
        for branch in node["children"]:
            condition = branch["condition"]
            feature = condition["attributeName"]
            threshold = float(condition["value"])
            observed = values[feature]
            kind = condition["rm_object_type"].rsplit(".", 1)[-1]

            if kind == "GreaterSplitCondition":
                matches = observed > threshold
            elif kind == "LessEqualsSplitCondition":
                matches = observed <= threshold
            else:
                raise RuntimeError(f"Unsupported tree split: {kind}")

            if matches:
                chosen = branch["child"]
                break

        if chosen is None:
            raise RuntimeError("No matching child found in saved regression tree")
        node = chosen

    value = node.get("value")
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise RuntimeError(f"Invalid regression leaf value: {value!r}")
    return float(value)


def predict(request: dict[str, Any]) -> float:
    inputs = validate_inputs(request, INPUT_KEYS)
    values = dict(zip(MODEL_ATTRIBUTES, inputs))
    predictions = [tree_prediction(tree["root"], values) for tree in FOREST]
    return sum(predictions) / len(predictions)


def predict_next_day(request: dict[str, Any]) -> float:
    inputs = validate_inputs(request, NEXT_DAY_INPUT_KEYS)
    result = NEXT_DAY_INTERCEPT + sum(
        value * coefficient
        for value, coefficient in zip(inputs, NEXT_DAY_COEFFICIENTS)
    )
    if not math.isfinite(result):
        raise ValueError("Prediction result is not finite")
    return result


class Handler(BaseHTTPRequestHandler):
    server_version = "AirAwareLocalAPI/1.0"

    def send_json(self, status: int, body: dict[str, Any]) -> None:
        encoded = json.dumps(body, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self.send_json(200, {
                "status": "ok",
                "model": "AirAware Random Forest + Next-Day Linear Regression",
                "trees": len(FOREST),
                "next_day_prediction": True,
            })
        elif self.path == "/":
            self.send_json(200, {
                "service": "AirAware AQI prediction API",
                "predict": "POST /predict",
                "predict_next_day": "POST /predict_next_day",
                "health": "GET /health",
            })
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path not in ("/predict", "/predict_next_day"):
            self.send_json(404, {"error": "Not found"})
            return

        if API_KEY and not hmac.compare_digest(
            self.headers.get("X-API-Key", ""), API_KEY
        ):
            self.send_json(401, {"error": "Missing or invalid X-API-Key"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 65536:
                raise ValueError("Request body must be between 1 and 65,536 bytes")

            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError("Request body must be a JSON object")

            if self.path == "/predict":
                result = predict(body)
                self.send_json(200, {"predicted_AQI": round(result, 6)})
            else:
                result = predict_next_day(body)
                self.send_json(200, {"predicted_AQI_next_day": round(result, 6)})

        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
        except Exception:
            self.send_json(500, {"error": "Prediction failed"})

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"{self.address_string()} - {fmt % args}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Serve the AirAware AQI prediction API locally"
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(
        f"AirAware API listening on {args.host}:{args.port}; "
        f"loaded {len(FOREST)} Random Forest trees",
        flush=True,
    )
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
