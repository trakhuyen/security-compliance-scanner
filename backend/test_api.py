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

def test_get_scan_not_found():
  response = client.get("/scan/9999")
  assert response.status_code == 404
  assert response.json()["detail"] == "Scan not found"

def test_get_single_scan():
  post_response = client.post("/scan", json={
    "ssh_root_login": False,
    "password_min_length": 15,
    "firewall_enabled": True,
    "audit_logging_enabled": True,
    "ntp_enabled": True
  })
  assert post_response.status_code == 200

  scan_id = post_response.json()["scan_id"]
  get_response = client.get(f"/scan/{scan_id}")
  assert get_response.status_code == 200
  data = get_response.json()
  assert data["id"] == scan_id
  assert data["score"] == 100
  assert data["findings"] == []

def test_list_scans():
  # Create two scans
  first_response = client.post("/scan", json={
    "ssh_root_login": False,
    "password_min_length": 15,
    "firewall_enabled": True,
    "audit_logging_enabled": True,
    "ntp_enabled": True
  })
  assert first_response.status_code == 200

  second_response = client.post("/scan", json={
    "ssh_root_login": True,
    "password_min_length": 6,
    "firewall_enabled": False,
    "audit_logging_enabled": False,
    "ntp_enabled": False
  })
  assert second_response.status_code == 200

  scan_response = client.get("/scans")
  assert scan_response.status_code == 200
  
  scans = scan_response.json()
  assert isinstance(scans, list)
  assert len(scans) >= 2
  assert scans[0]["id"] > scans[1]["id"]  # Ensure the scans are ordered by id descending