from datetime import datetime, timezone
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .agent import SRDAssistAgent, get_agent
from .auth import current_user
from .prediction_service import (
    MODEL_VERSION,
    PredictionService,
    get_prediction_service,
)
from .schemas import (
    ChatRequest,
    ChatResponse,
    SensorPredictionRequest,
    SensorPredictionResponse,
    UserContext,
)
from .settings import get_settings


settings = get_settings()

app = FastAPI(
    title="SRD Assist API",
    version="1.1.0",
    description=(
        "API para asistencia documental y predicción del éxito "
        "de sesiones de rehabilitación."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Demo-User",
        "X-Demo-Role",
    ],
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": MODEL_VERSION,
        "demo_mode": settings.demo_mode,
    }


@app.post("/api/index")
def rebuild_index(
    user: UserContext = Depends(current_user),
    agent: SRDAssistAgent = Depends(get_agent),
):
    if user.role not in {"admin", "kinesiologo"}:
        raise HTTPException(
            status_code=403,
            detail="Solo el personal puede reconstruir el índice",
        )

    return {"chunks_indexed": agent.rag.build_index(reset=True)}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    authorization: Annotated[str | None, Header()] = None,
    user: UserContext = Depends(current_user),
    agent: SRDAssistAgent = Depends(get_agent),
):
    token = (
        authorization.removeprefix("Bearer ").strip()
        if authorization
        else None
    )

    return await agent.answer(request, user, token)


@app.post(
    "/api/predict",
    response_model=SensorPredictionResponse,
    summary="Predecir el éxito de una sesión",
)
def predict_session_success(
    request: SensorPredictionRequest,
    user: UserContext = Depends(current_user),
    predictor: PredictionService = Depends(get_prediction_service),
):
    if user.role not in {"admin", "kinesiologo"}:
        raise HTTPException(
            status_code=403,
            detail="Solo el personal autorizado puede solicitar predicciones",
        )

    prediction = predictor.predict(
        cumplimiento_pct=request.cumplimiento_pct,
        repeticiones_validas_pct=request.repeticiones_validas_pct,
        dolor_0_10=request.dolor_0_10,
        mejora_temprana_puntos=request.mejora_temprana_puntos,
    )

    return SensorPredictionResponse(
        prediction_id=str(uuid4()),
        session_id=request.session_id,
        **prediction,
        model_version=MODEL_VERSION,
        generated_at=datetime.now(timezone.utc).isoformat(),
        disclaimer=(
            "Prototipo académico entrenado con datos simulados. "
            "El resultado apoya la decisión y no reemplaza "
            "la evaluación del kinesiólogo."
        ),
    )