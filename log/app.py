from datetime import datetime, timezone

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)

ATTEMPTS = Counter(
    "log_attempts",
    "Liczba prób sprawdzenia hasła zarejestrowanych przez usługę log",
    ["found"],
)


@app.post("/log")
def log_attempt():
    data = request.get_json(silent=True) or {}
    found = bool(data.get("found"))

    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hash_prefix": str(data.get("hash_prefix", ""))[:5],
        "found": found,
    }
    ATTEMPTS.labels(found="true" if found else "false").inc()
    print(f"log: {entry}", flush=True)
    return jsonify({"status": "logged"}), 201


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}