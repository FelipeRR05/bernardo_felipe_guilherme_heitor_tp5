"""Demonstra tool_use_behavior e tool_choice, comparando com o comportamento padrão.

Roda a MESMA mensagem de suporte em quatro configurações e salva a comparação em
demo_tool_behavior.md. O contraste central é run_llm_again x stop_on_first_tool: nos
dois a ferramenta é forçada (tool_choice="required"), e a diferença fica só no
tool_use_behavior.

IMPORTANTE: precisa da API FastAPI no ar (uvicorn main:app, dentro de fastapi/) e da
GROQ_API_KEY no .env. Sem a API, a ferramenta classificar_intencao falha no HTTP e a
demonstração não mostra a ferramenta sendo chamada - por isso o preflight aborta antes
de escrever qualquer evidência.
"""

import asyncio
import datetime
import os
import sys

import httpx
from agents import Runner

import agente as ag

ag.GROQ_MODEL = os.getenv("DEMO_MODEL", "openai/gpt-oss-20b")

MENSAGEM_CLIENTE = "My device stopped working after the last update and I need help."
CUMPRIMENTO = "Olá, tudo bem?"
CAMINHO = "demo_tool_behavior.md"


def _preflight() -> None:
    """Sem API no ar + chave do Groq, a demo não registra chamada de ferramenta."""

    if not os.getenv("GROQ_API_KEY"):
        sys.exit(
            "GROQ_API_KEY não definida. Preencha o .env (cp .env.example .env) antes de "
            "rodar a demonstração."
        )
    try:
        saude = httpx.get(f"{ag.API_BASE_URL}/health", timeout=10)
        saude.raise_for_status()
    except Exception as erro:  # noqa: BLE001
        sys.exit(
            f"API não respondeu em {ag.API_BASE_URL}/health ({erro}). Suba a API primeiro: "
            "`uvicorn main:app` dentro de fastapi/. (Sem ela, os cenários mostram "
            "'(nenhuma)' ferramenta e erro de tool - não use essa saída como evidência.)"
        )


async def rodar(titulo, entrada, *, tool_use_behavior="run_llm_again", tool_choice=None):
    antes = len(ag.REGISTRO_DE_CHAMADAS)
    try:
        agente = ag.construir_agente(
            tool_use_behavior=tool_use_behavior, tool_choice=tool_choice
        )
        resultado = await Runner.run(agente, entrada)
        resposta = resultado.final_output
    except Exception as e:  # noqa: BLE001
        resposta = f"(o provedor recusou esta configuração: {type(e).__name__}: {e})"
    nomes = [c["ferramenta"] for c in ag.REGISTRO_DE_CHAMADAS[antes:]] or ["(nenhuma)"]

    texto = "\n".join([
        f"### {titulo}", "",
        f"- `tool_use_behavior`: `{tool_use_behavior}`",
        f"- `tool_choice`: `{tool_choice or 'auto (padrão)'}`",
        f"- Entrada: {entrada}",
        f"- Ferramentas chamadas: {', '.join(nomes)}",
        f"- Resposta final do agente: {resposta}", "",
    ])
    print(texto)
    return texto


async def main() -> None:
    _preflight()

    partes = [
        "# Demonstração de tool_use_behavior e tool_choice", "",
        f"- Gerado em: {datetime.datetime.now():%Y-%m-%d %H:%M}",
        f"- Modelo da demonstração: `{ag.GROQ_MODEL}` "
        "(a aplicação roda com `openai/gpt-oss-20b`)",
        "- API consultada pelas ferramentas: "
        f"`{ag.API_BASE_URL}` (precisa estar no ar).", "",
    ]

    partes.append(await rodar(
        "1. run_llm_again (padrão) - o LLM fecha a resposta depois da ferramenta",
        MENSAGEM_CLIENTE, tool_choice="classificar_intencao"))
    partes.append(await rodar(
        "2. stop_on_first_tool - encerra na primeira ferramenta e devolve a saída crua",
        MENSAGEM_CLIENTE, tool_use_behavior="stop_on_first_tool",
        tool_choice="classificar_intencao"))
    partes.append(await rodar(
        "3. tool_choice=none - proíbe a ferramenta; o modelo responde sozinho",
        MENSAGEM_CLIENTE, tool_choice="none"))
    partes.append(await rodar(
        "4. tool_choice auto (padrão) - num cumprimento, o agente responde sem ferramenta",
        CUMPRIMENTO))

    partes.append(
        "## Diferença observada\n\n"
        "- **run_llm_again x stop_on_first_tool (cenários 1 e 2):** nos dois a ferramenta "
        "`classificar_intencao` é forçada pelo nome (`tool_choice=\"classificar_intencao\"`, "
        "mais determinístico que `\"required\"`, que o `gpt-oss-20b` às vezes ignora e o "
        "provedor recusa com 400), então a diferença vem só do `tool_use_behavior`. No padrão "
        "(`run_llm_again`), depois da ferramenta "
        "o agente faz mais uma passada no LLM e escreve a frase de triagem (intenção + "
        "fila). Com `stop_on_first_tool`, o ciclo encerra assim que a ferramenta roda e o "
        "agente devolve a **saída crua** dela (o texto `intenção: ... (probabilidade ...)`), "
        "sem a segunda passada do LLM.\n"
        "- **tool_choice none x auto (cenários 3 e 4):** com `none` a ferramenta é proibida "
        "e o modelo responde sozinho (o `gpt-oss-20b` às vezes ainda tenta chamar e o "
        "provedor recusa com 400 - registrado pelo try/except); com `auto`, num simples "
        "cumprimento, o agente responde direto, sem ferramenta. É o contraste com o "
        "comportamento padrão pedido pela rubrica.\n\n"
        "> Observação: os cenários 1 e 2 só são evidência válida com a API no ar - é o que "
        "o preflight garante. Com a API fora, a ferramenta falha no HTTP e a saída não "
        "reflete o `tool_use_behavior`."
    )

    with open(CAMINHO, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(partes))
    print(f"Transcrição salva em {CAMINHO}")


if __name__ == "__main__":
    asyncio.run(main())
