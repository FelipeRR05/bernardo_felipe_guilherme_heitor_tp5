"""Agente de triagem de intenção (OpenAI Agents SDK, LLM servido pelo Groq)."""

import os

import httpx

try:
    import pathlib as _pathlib

    from dotenv import load_dotenv

    load_dotenv(_pathlib.Path(__file__).resolve().parent / ".env")
except ImportError:
    pass
from agents import (
    Agent,
    ModelSettings,
    OpenAIChatCompletionsModel,
    function_tool,
    set_tracing_disabled,
)
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
AGENTE_USUARIO = os.getenv("AGENTE_USUARIO", "admin")
AGENTE_SENHA = os.getenv("AGENTE_SENHA", "admin123")

GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

set_tracing_disabled(True)

REGISTRO_DE_CHAMADAS: list[dict] = []

_token: str | None = None


def _obter_token() -> str:
    global _token
    if _token is None:
        resposta = httpx.post(
            f"{API_BASE_URL}/auth/token",
            data={"username": AGENTE_USUARIO, "password": AGENTE_SENHA},
            timeout=30,
        )
        resposta.raise_for_status()
        _token = resposta.json()["access_token"]
    return _token


@function_tool
def classificar_intencao(texto: str) -> str:
    """Classifica a intenção de uma mensagem de cliente via POST /classify."""

    resposta = httpx.post(
        f"{API_BASE_URL}/classify",
        headers={"Authorization": f"Bearer {_obter_token()}"},
        json={"texto": texto},
        timeout=30,
    )
    resposta.raise_for_status()
    dados = resposta.json()
    REGISTRO_DE_CHAMADAS.append(
        {
            "ferramenta": "classificar_intencao",
            "texto": texto,
            "intencao": dados["intencao"],
            "probabilidade": dados["probabilidade"],
        }
    )
    return f"intenção: {dados['intencao']} (probabilidade {dados['probabilidade']:.2f})"


class BuscaDePredicao(BaseModel):
    """Input tipado da ferramenta buscar_predicao."""

    predicao_id: int = Field(..., ge=1, description="ID da predição a consultar.")


@function_tool
def buscar_predicao(entrada: BuscaDePredicao) -> str:
    """Busca uma predição por ID via GET /predictions/{id} (só a do próprio usuário)."""

    resposta = httpx.get(
        f"{API_BASE_URL}/predictions/{entrada.predicao_id}",
        headers={"Authorization": f"Bearer {_obter_token()}"},
        timeout=30,
    )
    if resposta.status_code == 200:
        d = resposta.json()
        REGISTRO_DE_CHAMADAS.append(
            {"ferramenta": "buscar_predicao", "predicao_id": entrada.predicao_id,
             "intencao": d["intencao"]}
        )
        return (
            f"Predição {d['id']}: texto \"{d['texto']}\", intenção \"{d['intencao']}\", "
            f"criada em {d['criado_em']}."
        )
    if resposta.status_code == 404:
        REGISTRO_DE_CHAMADAS.append(
            {"ferramenta": "buscar_predicao", "predicao_id": entrada.predicao_id,
             "intencao": "não encontrada"}
        )
        return (
            f"Predição {entrada.predicao_id} não encontrada "
            "(não existe ou não pertence a este usuário)."
        )
    return f"Erro ao buscar a predição: HTTP {resposta.status_code}."


INSTRUCOES = (
    "Você é um assistente interno de triagem de uma equipe de suporte ao cliente. As "
    "mensagens dos clientes chegam em inglês; você fala com a equipe em português do "
    "Brasil.\n\n"
    "Para cada mensagem de cliente, primeiro use a ferramenta classificar_intencao para "
    "descobrir a intenção. Depois responda em uma ou duas frases: diga qual é a intenção "
    "e para qual fila o chamado deve ir (financeiro para cobrança e reembolso, retenção "
    "para cancelamento, suporte técnico para defeitos, e atendimento para dúvidas de "
    "produto).\n\n"
    "Se a equipe pedir os detalhes de uma predição específica por número/ID, use a "
    "ferramenta buscar_predicao com esse ID.\n\n"
    "Não invente dados do cliente nem prometa prazos. Se a mensagem for só um "
    "cumprimento, responda sem usar nenhuma ferramenta."
)


def construir_modelo() -> OpenAIChatCompletionsModel:
    cliente = AsyncOpenAI(base_url=GROQ_BASE_URL, api_key=os.environ["GROQ_API_KEY"])
    return OpenAIChatCompletionsModel(model=GROQ_MODEL, openai_client=cliente)


def construir_agente(
    *,
    tool_use_behavior: str = "run_llm_again",
    tool_choice: str | None = None,
) -> Agent:
    ajustes = ModelSettings(tool_choice=tool_choice) if tool_choice else ModelSettings()
    return Agent(
        name="Atendente de suporte",
        instructions=INSTRUCOES,
        tools=[classificar_intencao, buscar_predicao],
        model=construir_modelo(),
        model_settings=ajustes,
        tool_use_behavior=tool_use_behavior,
    )
