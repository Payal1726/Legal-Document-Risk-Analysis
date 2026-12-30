import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_raw_text_and_analysis_flow():
    # 1. Post raw text
    sample_text = (
        "SECTION 1. TERMINATION\n"
        "Employer may terminate this contract immediately without cause and with zero severance pay.\n\n"
        "SECTION 2. NON-COMPETE\n"
        "Employee shall not engage in any competing activity for 3 years worldwide."
    )
    res_upload = client.post("/api/documents/raw", json={"title": "Test Employment Agreement", "text": sample_text})
    assert res_upload.status_code == 200
    doc_data = res_upload.json()
    doc_id = doc_data["document_id"]
    assert doc_id is not None

    # 2. Trigger analysis
    res_analysis = client.post("/api/analysis", json={"document_id": doc_id, "text": sample_text, "filename": "Test Employment Agreement"})
    assert res_analysis.status_code == 200
    analysis_data = res_analysis.json()
    assert analysis_data["overall_risk_level"] == "High"
    assert analysis_data["high_risk_count"] >= 1
    assert len(analysis_data["clauses"]) >= 2
    analysis_id = analysis_data["id"]

    # 3. Retrieve analysis by ID
    res_get = client.get(f"/api/analysis/{analysis_id}")
    assert res_get.status_code == 200
    assert res_get.json()["id"] == analysis_id

    # 4. Generate PDF report
    res_pdf = client.get(f"/api/reports/{analysis_id}/pdf")
    assert res_pdf.status_code == 200
    assert res_pdf.headers["content-type"] == "application/pdf"
    assert len(res_pdf.content) > 1000

def test_web_analyze_endpoint():
    tos_text = (
        "TERMS OF SERVICE\n\n"
        "We reserve the right to modify these terms at any time without prior notice. "
        "You waive any right to participate in a class action lawsuit against the company. "
        "We disclaim all warranties and assume no liability whatsoever for damages."
    )
    response = client.post("/api/web/analyze", json={
        "url": "https://example.com/terms",
        "title": "Example Terms of Service",
        "page_text": tos_text
    })
    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "browser_extension"
    assert data["high_risk_count"] >= 1
    assert data["overall_risk_level"] in ["High", "Medium"]

def test_auth_registration_and_login():
    import uuid
    uid = str(uuid.uuid4())[:8]
    email = f"user_{uid}@example.com"
    pwd = "StrongPassword123!"

    # 1. Register
    reg_res = client.post("/api/auth/register", json={
        "username": f"user_{uid}",
        "email": email,
        "password": pwd,
        "full_name": "Test Counsel",
        "role": "Corporate Counsel"
    })
    assert reg_res.status_code == 200
    token_data = reg_res.json()
    token = token_data["access_token"]
    assert token is not None
    assert token_data["user"]["email"] == email

    # 2. Login
    login_res = client.post("/api/auth/login", json={
        "email": email,
        "password": pwd
    })
    assert login_res.status_code == 200
    assert login_res.json()["access_token"] is not None

    # 3. Get /me
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email

def test_demo_login():
    demo_res = client.post("/api/auth/demo")
    assert demo_res.status_code == 200
    data = demo_res.json()
    assert "access_token" in data
    assert data["user"]["full_name"] == "Alex Vance, Esq."

