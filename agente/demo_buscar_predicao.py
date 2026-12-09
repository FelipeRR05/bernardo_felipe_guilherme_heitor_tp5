"""Demonstra a @function_tool adicional (buscar_predicao) sendo chamada pelo agente.

Fluxo: cria uma predição real via POST /predict (ela fica gravada com o owner_id do
token), depois pede ao agente os detalhes dessa predição por ID. O agente decide,
sozinho, usar a ferramenta buscar_predicao (input tipado por Pydantic) no ciclo de
raciocínio. O script comprova a chamada lendo o REGISTRO_DE_CHAMADAS e salva a
transcrição em demo_buscar_predicao.md.

Pré-requisitos: a API FastAPI no ar (uvicorn main:app, dentro de fastapi/) e a
GROQ_API_KEY definida no .env. Sem isso o script aborta com uma mensagem clara, em vez
de gerar uma evidência quebrada.
"""

import asyncio
import datetime
import os
import sys

import httpx
from agents import Runner

import agente as ag


def _preflight() -> None:
    """Garante API no ar + chave do Groq antes de rodar, pra não gerar evidência falsa."""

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
            "`uvicorn main:app` dentro de fastapi/."
        )


def _criar_predicao(texto: str) -> int:
    """Cria uma predição real (POST /predict) e devolve o ID gerado, do próprio usuário."""

    resposta = httpx.post(
        f"{ag.API_BASE_URL}/predict",
        headers={"Authorization": f"Bearer {ag._obter_token()}"},
        json={"texto": texto},
        timeout=30,
    )
    resposta.raise_for_status()
    return resposta.json()["id"]


CAMINHO = "demo_buscar_predicao.md"


async def _rodar_turno(agente, titulo: str, mensagem: str) -> str:
    antes = len(ag.REGISTRO_DE_CHAMADAS)
    resultado = await Runner.run(agente, mensagem)
    chamadas = ag.REGISTRO_DE_CHAMADAS[antes:]
    nomes = [c["ferramenta"] for c in chamadas] or ["(nenhuma)"]

    linhas = [
        f"### {titulo}",
        "",
        f"**Equipe:** {mensagem}",
        "",
        f"- Ferramentas chamadas pelo agente: `{', '.join(nomes)}`",
    ]
    for c in chamadas:
        if c["ferramenta"] == "buscar_predicao":
            linhas.append(
                f"  - `buscar_predicao(predicao_id={c['predicao_id']})` "
                f"-> intenção: {c['intencao']}"
            )
    linhas += [f"**Agente:** {resultado.final_output}", ""]

    texto = "\n".join(linhas)
    print(texto)
    return texto


async def main() -> None:
    _preflight()

    # 1. cria uma predição real, pra ter um ID do próprio usuário para consultar
    predicao_id = _criar_predicao(
        "My laptop screen is flickering after the latest firmware update."
    )
    print(f"Predição criada para a demonstração: id={predicao_id}\n")

    agente = ag.construir_agente()

    partes = [
        "# Demonstração da ferramenta adicional `buscar_predicao`",
        "",
        f"- Gerado em: {datetime.datetime.now():%Y-%m-%d %H:%M}",
        f"- Modelo: `{ag.GROQ_MODEL}` (Groq, via OpenAI Agents SDK)",
        f"- Predição criada para o teste: `id={predicao_id}` "
        "(via `POST /predict`, do próprio usuário)",
        "- Ferramenta exercida: `buscar_predicao(entrada: BuscaDePredicao)`, input tipado "
        "por Pydantic (`predicao_id: int >= 1`), chama `GET /predictions/{id}`.",
        "",
    ]

    # 2. pede o ID existente -> o agente deve chamar buscar_predicao e devolver os dados
    partes.append(
        await _rodar_turno(
            agente,
            "1. ID existente - o agente chama a ferramenta e devolve os dados",
            f"Me passa os detalhes da predição número {predicao_id}, por favor.",
        )
    )

    # 3. pede um ID inexistente -> mesma ferramenta, tratando o 404 (não vaza de outro dono)
    partes.append(
        await _rodar_turno(
            agente,
            "2. ID inexistente - a ferramenta trata o 404 sem vazar dados de outro usuário",
            "E a predição número 999999? Me dá os detalhes dela.",
        )
    )

    # 4. prova objetiva de que a ferramenta entrou no ciclo de raciocínio
    chamou = any(
        c["ferramenta"] == "buscar_predicao" for c in ag.REGISTRO_DE_CHAMADAS
    )
    partes.append(
        "## Verificação\n\n"
        f"- `buscar_predicao` foi chamada pelo agente nesta execução: "
        f"**{'sim' if chamou else 'não'}**.\n"
        "- A chamada partiu do próprio ciclo de raciocínio do agente (o LLM escolheu a "
        "ferramenta a partir da instrução), não de uma chamada direta no código.\n"
    )

    with open(CAMINHO, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(partes))
    print(f"Transcrição salva em {CAMINHO}")

    if not chamou:
        sys.exit(
            "ATENÇÃO: o agente não chamou buscar_predicao nesta execução. Rode de novo "
            "(o modelo é não-determinístico); se persistir, confirme que a predição foi "
            "criada e que a instrução do agente está carregada."
        )


if __name__ == "__main__":
    asyncio.run(main())
