from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200


def test_framework_flow():
    create = client.post("/api/frameworks", json={"name": "Test FW", "description": "d"})
    assert create.status_code == 200
    fw_id = create.json()["id"]

    version = client.post(f"/api/frameworks/{fw_id}/versions", json={"version_label": "v1"})
    assert version.status_code == 200

    lst = client.get("/api/frameworks")
    assert lst.status_code == 200
    assert any(f["id"] == fw_id for f in lst.json())
