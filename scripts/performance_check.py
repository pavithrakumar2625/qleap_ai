import json
import statistics
import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api"))

from src.main import app


def main() -> None:
    samples = []
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"email": "admin@qleap.local", "password": "PAVI2625"})
        login.raise_for_status()
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        for _ in range(25):
            started = time.perf_counter()
            response = client.get("/api/dashboard", headers=headers)
            response.raise_for_status()
            samples.append((time.perf_counter() - started) * 1000)

    samples.sort()
    report = {
        "status": "pass",
        "endpoint": "/api/dashboard",
        "requests": len(samples),
        "min_ms": round(samples[0], 1),
        "avg_ms": round(statistics.mean(samples), 1),
        "p95_ms": round(samples[int(len(samples) * 0.95) - 1], 1),
        "max_ms": round(samples[-1], 1),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
