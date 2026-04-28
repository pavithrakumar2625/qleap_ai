import os
import unittest
from pathlib import Path


class QLeapApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.test_dir = Path(__file__).resolve().parent / ".tmp"
        cls.test_dir.mkdir(exist_ok=True)
        cls.db_path = cls.test_dir / "qleap-test.db"
        if cls.db_path.exists():
            cls.db_path.unlink()

        os.environ["QLEAP_DATABASE_URL"] = f"sqlite:///{cls.db_path.as_posix()}"
        os.environ["QLEAP_GROQ_API_KEY"] = ""
        os.environ["QLEAP_ADMIN_PASSWORD"] = "PAVI2625"

        from fastapi.testclient import TestClient

        from src.db.database import Base, engine
        from src.db.seed import main as seed_main
        from src.main import app

        Base.metadata.create_all(bind=engine)
        seed_main()
        cls.engine = engine
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()
        cls.engine.dispose()
        if cls.db_path.exists():
            cls.db_path.unlink()

    def auth_headers(self) -> dict[str, str]:
        response = self.client.post("/api/auth/login", json={"email": "admin@qleap.local", "password": "PAVI2625"})
        self.assertEqual(response.status_code, 200)
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    def test_health(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["database"], "ok")

    def test_login_and_me(self) -> None:
        response = self.client.post("/api/auth/login", json={"email": "admin@qleap.local", "password": "PAVI2625"})
        self.assertEqual(response.status_code, 200)
        token = response.json()["access_token"]
        me = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me.status_code, 200)

    def test_dashboard(self) -> None:
        response = self.client.get("/api/dashboard", headers=self.auth_headers())
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_auth(self) -> None:
        response = self.client.get("/api/dashboard")
        self.assertEqual(response.status_code, 401)

    def test_qualification(self) -> None:
        response = self.client.get("/api/qualification", headers=self.auth_headers())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["overall_status"], "pass")

    def test_create_ticket(self) -> None:
        response = self.client.post("/api/tickets", headers=self.auth_headers(), json={
            "customer_name": "Dana Reed",
            "customer_email": "dana@example.com",
            "subject": "Need billing help",
            "summary": "Unable to verify invoice history."
        })
        self.assertEqual(response.status_code, 201)

    def test_create_bug(self) -> None:
        response = self.client.post("/api/bugs", headers=self.auth_headers(), json={
            "title": "Safari launcher flicker",
            "description": "Launcher repaints after focus restore.",
            "severity": "medium",
            "environment": "production"
        })
        self.assertEqual(response.status_code, 201)

    def test_smartfix(self) -> None:
        response = self.client.post("/api/ai/smartfix-preview", headers=self.auth_headers(), json={
            "title": "Smoke smartfix",
            "description": "The application crashes during smoke QA",
            "environment": "production",
            "attachments_summary": "browser log",
            "stack_trace": "500 Internal Server Error"
        })
        self.assertEqual(response.status_code, 200)

    def test_widget_submission(self) -> None:
        response = self.client.post("/api/widget/submissions", json={
            "submission_type": "feedback",
            "customer_name": "Guest",
            "customer_email": "guest@example.com",
            "subject": "Need roadmap visibility",
            "message": "Please make roadmap sharing easier.",
            "page_url": "http://127.0.0.1:4302",
            "metadata": {"source": "test"}
        })
        self.assertEqual(response.status_code, 201)

    def test_security_headers(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")


if __name__ == "__main__":
    unittest.main()
