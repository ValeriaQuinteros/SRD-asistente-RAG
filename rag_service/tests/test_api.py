from fastapi.testclient import TestClient

from src.main import app
from src.settings import get_settings


client = TestClient(app)

DEMO_HEADERS_KINESIOLOGO = {
    "X-Demo-User": "predict-demo",
    "X-Demo-Role": "kinesiologo",
}

DEMO_HEADERS_ADMIN = {
    "X-Demo-User": "admin-demo",
    "X-Demo-Role": "admin",
}

DEMO_HEADERS_PACIENTE = {
    "X-Demo-User": "paciente-demo",
    "X-Demo-Role": "paciente",
}

VALID_PAYLOAD = {
    "session_id": "sesion-001",
    "cumplimiento_pct": 85,
    "repeticiones_validas_pct": 80,
    "dolor_0_10": 3,
    "mejora_temprana_puntos": 12,
}


def test_01_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["model"] == "srd-sintetico-v1"


def test_02_chat_requires_authentication(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "false")
    get_settings.cache_clear()

    try:
        response = client.post(
            "/api/chat",
            json={"question": "¿Cómo hago el ejercicio?"},
        )

        assert response.status_code == 401
    finally:
        get_settings.cache_clear()


def test_03_prediction_requires_authentication(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "false")
    get_settings.cache_clear()

    try:
        response = client.post(
            "/api/predict",
            json=VALID_PAYLOAD,
        )

        assert response.status_code == 401
    finally:
        get_settings.cache_clear()


def test_04_prediction_works_for_kinesiologist():
    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["session_id"] == "sesion-001"
    assert body["result"] == "probabilidad_alta_de_exito"
    assert body["probability_success"] == 0.7733
    assert body["model_version"] == "srd-sintetico-v1"


def test_05_prediction_works_for_admin():
    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_ADMIN,
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200


def test_06_prediction_rejects_patient_role():
    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_PACIENTE,
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 403


def test_07_prediction_rejects_missing_field():
    invalid_payload = VALID_PAYLOAD.copy()
    invalid_payload.pop("dolor_0_10")

    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=invalid_payload,
    )

    assert response.status_code == 422


def test_08_prediction_rejects_compliance_over_100():
    invalid_payload = VALID_PAYLOAD.copy()
    invalid_payload["cumplimiento_pct"] = 101

    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=invalid_payload,
    )

    assert response.status_code == 422


def test_09_prediction_rejects_negative_repetitions():
    invalid_payload = VALID_PAYLOAD.copy()
    invalid_payload["repeticiones_validas_pct"] = -1

    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=invalid_payload,
    )

    assert response.status_code == 422


def test_10_prediction_rejects_pain_over_10():
    invalid_payload = VALID_PAYLOAD.copy()
    invalid_payload["dolor_0_10"] = 11

    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=invalid_payload,
    )

    assert response.status_code == 422


def test_11_prediction_rejects_improvement_over_limit():
    invalid_payload = VALID_PAYLOAD.copy()
    invalid_payload["mejora_temprana_puntos"] = 31

    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=invalid_payload,
    )

    assert response.status_code == 422


def test_12_prediction_is_reproducible():
    first_response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=VALID_PAYLOAD,
    )

    second_response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=VALID_PAYLOAD,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_body = first_response.json()
    second_body = second_response.json()

    assert (
        first_body["probability_success"]
        == second_body["probability_success"]
    )
    assert first_body["result"] == second_body["result"]


def test_13_low_success_case_requires_review():
    low_success_payload = {
        "session_id": "sesion-002",
        "cumplimiento_pct": 20,
        "repeticiones_validas_pct": 25,
        "dolor_0_10": 9,
        "mejora_temprana_puntos": -5,
    }

    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=low_success_payload,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["result"] == "requiere_revision_del_kinesiologo"
    assert 0 <= body["probability_success"] <= 1
    assert 0 <= body["confidence"] <= 1


def test_14_response_contains_traceability_fields():
    response = client.post(
        "/api/predict",
        headers=DEMO_HEADERS_KINESIOLOGO,
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["prediction_id"]
    assert body["generated_at"]
    assert body["model_version"] == "srd-sintetico-v1"
    assert "datos simulados" in body["disclaimer"]