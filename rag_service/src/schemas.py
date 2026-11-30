from typing import Literal

from pydantic import BaseModel, Field


Role = Literal["admin", "kinesiologo", "paciente"]


class UserContext(BaseModel):
    user_id: str
    full_name: str
    role: Role


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=2000,
    )


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=1000,
    )
    patient_id: str | None = None
    conversation_id: str = Field(
        default="legacy-session",
        min_length=8,
        max_length=64,
        pattern=r"^[A-Za-z0-9_-]+$",
    )
    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=6,
    )


class SourceItem(BaseModel):
    title: str
    source_type: Literal[
        "internal",
        "external",
        "clinical_record",
    ]
    location: str | None = None
    url: str | None = None
    excerpt: str


class TraceInfo(BaseModel):
    trace_id: str
    intent: str
    rewritten_query: str
    retrieved_documents: int
    elapsed_ms: int


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    warning: str | None = None
    trace: TraceInfo


class SensorPredictionRequest(BaseModel):
    session_id: str = Field(
        min_length=1,
        max_length=100,
        description="Identificador único de la sesión",
        examples=["sesion-001"],
    )
    cumplimiento_pct: float = Field(
        ge=0,
        le=100,
        description="Porcentaje de cumplimiento del ejercicio",
        examples=[85],
    )
    repeticiones_validas_pct: float = Field(
        ge=0,
        le=100,
        description="Porcentaje de repeticiones realizadas correctamente",
        examples=[80],
    )
    dolor_0_10: float = Field(
        ge=0,
        le=10,
        description="Nivel de dolor informado por el paciente",
        examples=[3],
    )
    mejora_temprana_puntos: float = Field(
        ge=-10,
        le=30,
        description="Cambio observado durante las primeras sesiones",
        examples=[12],
    )


class SensorPredictionResponse(BaseModel):
    prediction_id: str
    session_id: str
    result: Literal[
        "probabilidad_alta_de_exito",
        "requiere_revision_del_kinesiologo",
    ]
    probability_success: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    model_version: str
    generated_at: str
    disclaimer: str