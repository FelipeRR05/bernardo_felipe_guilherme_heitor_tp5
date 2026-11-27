"""Modelos de entrada e saída da rota POST /classify."""

from pydantic import BaseModel, ConfigDict, Field


class ClassificationRequest(BaseModel):
    """Corpo da requisição de POST /classify."""

    model_config = ConfigDict(extra="forbid")

    texto: str = Field(
        min_length=1,
        max_length=5000,
        description="Texto da mensagem do cliente a ser classificada.",
        json_schema_extra={"examples": ["I was charged twice and I want a refund"]},
    )


class ClassificationResponse(BaseModel):
    """O que a rota devolve: a intenção prevista e a confiança nela."""

    intencao: str = Field(description="Intenção prevista para o texto.")
    probabilidade: float = Field(
        ge=0.0,
        le=1.0,
        description="Probabilidade da intenção prevista, entre 0 e 1.",
    )
