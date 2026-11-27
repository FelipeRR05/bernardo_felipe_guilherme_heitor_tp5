"""Roda uma conversa de 3 turnos com o agente e salva a transcrição em conversa.md.

Antes de rodar, a API precisa estar no ar (uvicorn main:app, dentro de fastapi/) e a
GROQ_API_KEY precisa estar definida. Veja o README desta pasta.

    python rodar_agente.py
"""

import asyncio
import datetime

from agents import Runner

from agente import GROQ_MODEL, REGISTRO_DE_CHAMADAS, construir_agente

# Três chamados de clientes (em inglês, como o dataset), com intenções diferentes.
TURNOS = [
    "My device stopped working after the last update and I need technical help.",
    "Please cancel my account, I no longer want to keep the service.",
    "I need a refund because the item arrived broken.",
]

CAMINHO_DA_CONVERSA = "conversa.md"


async def main() -> None:
    agente = construir_agente()

    partes = [
        "# Conversa de demonstração do agente",
        "",
        f"- Modelo: `{GROQ_MODEL}` (Groq, via OpenAI Agents SDK)",
        f"- Gerado em: {datetime.datetime.now():%Y-%m-%d %H:%M}",
        "- Ferramenta usada pelo agente: `classificar_intencao`, que chama `POST /classify`",
        "",
    ]

    entrada: list = []
    for numero, mensagem in enumerate(TURNOS, start=1):
        antes = len(REGISTRO_DE_CHAMADAS)
        entrada = entrada + [{"role": "user", "content": mensagem}]
        resultado = await Runner.run(agente, entrada)
        entrada = resultado.to_input_list()

        partes.append(f"## Turno {numero}")
        partes.append("")
        partes.append(f"**Cliente:** {mensagem}")
        partes.append("")
        for chamada in REGISTRO_DE_CHAMADAS[antes:]:
            partes.append(
                f"**Ferramenta `classificar_intencao`:** texto "
                f'"{chamada["texto"]}" -> {chamada["intencao"]} '
                f"(probabilidade {chamada['probabilidade']:.2f})"
            )
            partes.append("")
        partes.append(f"**Agente:** {resultado.final_output}")
        partes.append("")

        print(f"--- Turno {numero} ---")
        print("Cliente:", mensagem)
        print("Agente:", resultado.final_output, "\n")

    with open(CAMINHO_DA_CONVERSA, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(partes))
    print(f"Transcrição salva em {CAMINHO_DA_CONVERSA}")


if __name__ == "__main__":
    asyncio.run(main())
