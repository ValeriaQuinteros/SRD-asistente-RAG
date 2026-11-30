import random
from uuid import uuid4

from locust import HttpUser, between, task


class SRDPredictionUser(HttpUser):
    """Simula kinesiólogos solicitando predicciones simultáneamente."""

    wait_time = between(0.2, 0.8)

    headers = {
        "X-Demo-User": "locust-kinesiologo",
        "X-Demo-Role": "kinesiologo",
        "Content-Type": "application/json",
    }

    @task
    def predict_session_success(self):
        payload = {
            "session_id": f"carga-{uuid4()}",
            "cumplimiento_pct": random.randint(40, 100),
            "repeticiones_validas_pct": random.randint(40, 100),
            "dolor_0_10": random.randint(0, 10),
            "mejora_temprana_puntos": random.randint(-5, 25),
        }

        with self.client.post(
            "/api/predict",
            headers=self.headers,
            json=payload,
            name="POST /api/predict",
            catch_response=True,
        ) as response:

            if response.status_code != 200:
                response.failure(
                    f"Estado inesperado: {response.status_code}"
                )
                return

            body = response.json()

            required_fields = {
                "prediction_id",
                "session_id",
                "result",
                "probability_success",
                "confidence",
                "model_version",
                "generated_at",
                "disclaimer",
            }

            if not required_fields.issubset(body):
                response.failure(
                    "La respuesta no contiene todos los campos esperados"
                )
            elif body["model_version"] != "srd-sintetico-v1":
                response.failure("Versión incorrecta del modelo")
            else:
                response.success()