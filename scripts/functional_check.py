import json
import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api"))

from src.main import app


def auth_headers(client: TestClient) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"email": "admin@qleap.local", "password": "PAVI2625"})
    response.raise_for_status()
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def main() -> None:
    checks = []
    with TestClient(app) as client:
      headers = auth_headers(client)
      scenarios = [
          ("health", "GET", "/api/health", None, None),
          ("login", "POST", "/api/auth/login", {"email": "admin@qleap.local", "password": "PAVI2625"}, None),
          ("dashboard", "GET", "/api/dashboard", None, headers),
          ("qualification", "GET", "/api/qualification", None, headers),
          ("knowledge-base", "GET", "/api/knowledge-base", None, None),
          ("widget", "POST", "/api/widget/submissions", {
              "submission_type": "feedback",
              "customer_name": "QA",
              "customer_email": "qa@example.com",
              "subject": "Smoke widget",
              "message": "Smoke widget message",
              "page_url": "http://127.0.0.1:4302",
              "metadata": {"source": "functional-check"}
          }, None),
      ]
      for name, method, path, payload, auth in scenarios:
          started = time.perf_counter()
          response = client.request(method, path, json=payload, headers=auth)
          elapsed = (time.perf_counter() - started) * 1000
          checks.append({"name": name, "status": response.status_code, "duration_ms": round(elapsed, 1)})
          response.raise_for_status()

    print(json.dumps({"status": "pass", "checks": checks}, indent=2))


if __name__ == "__main__":
    main()
