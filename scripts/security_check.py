import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api"))

from src.main import app


def main() -> None:
    with TestClient(app) as client:
        health = client.get("/api/health")
        dashboard = client.get("/api/dashboard")
        login = client.post("/api/auth/login", json={"email": "admin@qleap.local", "password": "PAVI2625"})
        login.raise_for_status()
        token = login.json()["access_token"]
        me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    report = {
        "status": "pass",
        "checks": [
            {"name": "health_ok", "status": health.status_code},
            {"name": "auth_required_dashboard", "status": dashboard.status_code},
            {"name": "auth_me", "status": me.status_code},
            {"name": "x_content_type_options", "value": health.headers.get("X-Content-Type-Options")},
            {"name": "x_frame_options", "value": health.headers.get("X-Frame-Options")},
            {"name": "referrer_policy", "value": health.headers.get("Referrer-Policy")},
        ],
    }

    assert health.status_code == 200
    assert dashboard.status_code == 401
    assert me.status_code == 200
    assert health.headers.get("X-Content-Type-Options") == "nosniff"
    assert health.headers.get("X-Frame-Options") == "DENY"
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
