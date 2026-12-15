from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

def test_safe_scan():
  response = client.post("/scan", json={
    "ssh_root_login": False,
    "password_min_length": 15,
    "firewall_enabled": True,
    "audit_logging_enabled": True,
    "ntp_enabled": True
  })
  assert response.status_code == 200 
  assert response.json()["score"] == 100
  assert response.json()["coverage"] == "5/5"
  assert len(response.json()["unknowns"]) == 0
  assert len(response.json()["findings"]) == 0

def test_unsafe_scan():
  response = client.post("/scan", json={
    "ssh_root_login": True,
    "password_min_length": 6,
    "firewall_enabled": False,
    "audit_logging_enabled": False,
    "ntp_enabled": False
  })
  assert response.status_code == 200 
  assert response.json()["score"] == 0
  assert response.json()["coverage"] == "5/5"
  assert len(response.json()["unknowns"]) == 0
  assert len(response.json()["findings"]) == 5

def test_empty_scan():
  response = client.post("/scan", json={})
  assert response.status_code == 200 
  assert response.json()["score"] == None
  assert response.json()["coverage"] == "0/5"
  assert len(response.json()["unknowns"]) == 5
  assert len(response.json()["findings"]) == 0

def test_misspelled_scan():
  response = client.post("/scan", json={
    "ssh_root_log": True
  })
  assert response.status_code == 422

def test_password_min_length():
  response = client.post("/scan", json={
    "password_min_length": 14
  })
  assert response.status_code == 200
  assert response.json()["coverage"] == "1/5"

def test_password_too_short():
  response = client.post("/scan", json={
    "password_min_length": 13
  })
  assert response.status_code == 200
  assert response.json()["coverage"] == "1/5"
  assert response.json()["findings"][0]["id"] == "PWD-001"
  assert response.json()["score"] == 0

def test_ntp_disabled():
  response = client.post("/scan", json={
    "ntp_enabled": False
  })
  assert response.status_code == 200
  assert response.json()["coverage"] == "1/5"
  assert response.json()["findings"][0]["id"] == "NTP-001"
  assert response.json()["score"] == 0