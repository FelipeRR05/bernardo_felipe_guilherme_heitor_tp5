"""Agente de atendimento ao cliente construído com o OpenAI Agents SDK.

O LLM é servido pelo Groq, que tem um endpoint compatível com a API da OpenAI, então o
próprio OpenAI Agents SDK conversa com ele. A ferramenta `classificar_intencao` chama a
rota `POST /classify` da nossa API, que usa o modelo treinado no TP4.

Variáveis de ambiente (veja o .env.example):
    GROQ_API_KEY   chave do Groq (obrigatória)
    GROQ_MODEL     modelo do Groq (padrão: llama-3.3-70b-versatile)
    GROQ_BASE_URL  endpoint compatível (padrão: https://api.groq.com/openai/v1)
    API_BASE_URL   URL da nossa API (padrão: http://127.0.0.1:8000)
    AGENTE_USUARIO / AGENTE_SENHA  credenciais usadas para pegar o token JWT
"""

import os

import httpx

try:  # carrega o .env se o python-dotenv estiver instalado
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass
from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    function_tool,
    set_tracing_disabled,
)
from openai import AsyncOpenAI

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
AGENTE_USUARIO = os.getenv("AGENTE_USUARIO", "admin")
AGENTE_SENHA = os.getenv("AGENTE_SENHA", "admin123")

GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# O tracing padrão do SDK manda dados para a OpenAI. Como usamos o Groq, desligamos.
set_tracing_disabled(True)

# Registro das chamadas da ferramenta, para a transcrição mostrar o que o agente fez.
REGISTRO_DE_CHAMADAS: list[dict] = []

_token: str | None = None


def _obter_token() -> str:
    """Faz login na API uma vez e guarda o token JWT."""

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
    """Descobre a intenção de uma mensagem de cliente usando a API de classificação.

    Use sempre que o cliente descrever um pedido ou problema, para saber se é reembolso,
    cancelamento, cobrança, dúvida sobre produto ou problema técnico. Devolve a intenção
    prevista e a probabilidade.
    """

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
            "texto": texto,
            "intencao": dados["intencao"],
            "probabilidade": dados["probabilidade"],
        }
    )
    return f"intenção: {dados['intencao']} (probabilidade {dados['probabilidade']:.2f})"


INSTRUCOES = (
    "Você é um assistente interno de triagem de uma equipe de suporte ao cliente. As "
    "mensagens dos clientes chegam em inglês; você fala com a equipe em português do "
    "Brasil.\n\n"
    "Para cada mensagem de cliente, primeiro use a ferramenta classificar_intencao para "
    "descobrir a intenção. Depois responda em uma ou duas frases: diga qual é a intenção "
    "e para qual fila o chamado deve ir (financeiro para cobrança e reembolso, retenção "
    "para cancelamento, suporte técnico para defeitos, e atendimento para dúvidas de "
    "produto).\n\n"
    "Não invente dados do cliente nem prometa prazos. Se a mensagem for só um "
    "cumprimento, responda sem usar a ferramenta."
)


def construir_modelo() -> OpenAIChatCompletionsModel:
    """Cria o modelo do Groq pelo cliente compatível com a OpenAI."""

    cliente = AsyncOpenAI(base_url=GROQ_BASE_URL, api_key=os.environ["GROQ_API_KEY"])
    return OpenAIChatCompletionsModel(model=GROQ_MODEL, openai_client=cliente)


def construir_agente() -> Agent:
    """Monta o agente com o system prompt, a ferramenta e o modelo."""

    return Agent(
        name="Atendente de suporte",
        instructions=INSTRUCOES,
        tools=[classificar_intencao],
        model=construir_modelo(),
    )
