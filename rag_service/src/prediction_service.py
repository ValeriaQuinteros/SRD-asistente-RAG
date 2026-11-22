from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd


MODEL_VERSION = "srd-sintetico-v1"
MODEL_PATH = Path(__file__).resolve().parents[2] / "model" / "model.joblib"


class PredictionService:
    """Carga el modelo SRD entrenado y genera predicciones reproducibles."""

    def __init__(self) -> None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"No se encontró el modelo entrenado en: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)

    def predict(
        self,
        cumplimiento_pct: float,
        repeticiones_validas_pct: float,
        dolor_0_10: float,
        mejora_temprana_puntos: float,
    ) -> dict:

        features = pd.DataFrame(
            [
                {
                    "cumplimiento_pct": cumplimiento_pct,
                    "repeticiones_validas_pct": repeticiones_validas_pct,
                    "dolor_0_10": dolor_0_10,
                    "mejora_temprana_puntos": mejora_temprana_puntos,
                }
            ]
        )

        predicted_class = int(self.model.predict(features)[0])
        probability_success = float(self.model.predict_proba(features)[0][1])

        return {
            "result": (
                "probabilidad_alta_de_exito"
                if predicted_class == 1
                else "requiere_revision_del_kinesiologo"
            ),
            "probability_success": round(probability_success, 4),
            "confidence": round(
                max(probability_success, 1 - probability_success), 4
            ),
        }


@lru_cache
def get_prediction_service() -> PredictionService:
    return PredictionService()