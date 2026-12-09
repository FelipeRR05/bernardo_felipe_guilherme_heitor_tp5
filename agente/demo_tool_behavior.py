import asyncio
import datetime
import os

from agents import Runner

import agente as ag

ag.GROQ_MODEL = os.getenv("DEMO_MODEL", "openai/gpt-oss-20b")

MENSAGEM_CLIENTE = "My device stopped working after the last update and I need help."
CUMPRIMENTO = "Olá, tudo bem?"
CAMINHO = "demo_tool_behavior.md"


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
    partes = [
        "# Demonstração de tool_use_behavior e tool_choice", "",
        f"- Gerado em: {datetime.datetime.now():%Y-%m-%d %H:%M}",
        f"- Modelo da demonstração: `{ag.GROQ_MODEL}` "
        "(a aplicação roda com `openai/gpt-oss-20b`)", "",
    ]

    partes.append(await rodar(
        "1. run_llm_again - o LLM fecha a resposta depois da ferramenta",
        MENSAGEM_CLIENTE, tool_choice="required"))
    partes.append(await rodar(
        "2. stop_on_first_tool - encerra na primeira ferramenta e devolve a saída crua",
        MENSAGEM_CLIENTE, tool_use_behavior="stop_on_first_tool", tool_choice="required"))
    partes.append(await rodar(
        "3. tool_choice=none - proíbe a ferramenta; o modelo responde sozinho",
        MENSAGEM_CLIENTE, tool_choice="none"))
    partes.append(await rodar(
        "4. tool_choice auto - num cumprimento, o agente responde sem ferramenta",
        CUMPRIMENTO))

    partes.append(
        "## Diferença observada\n\n"
        "- **run_llm_again vs stop_on_first_tool (1 e 2):** com os dois forçando a "
        "ferramenta, a diferença fica no `tool_use_behavior`. No padrão, depois da "
        "ferramenta o agente faz mais uma passada no LLM para escrever a frase de "
        "triagem; com `stop_on_first_tool` ele para e devolve o texto cru da ferramenta.\n"
        "- **tool_choice none vs auto (3 e 4):** com `none` o modelo é proibido de usar "
        "ferramenta e responde sozinho; com `auto`, num cumprimento ele responde direto, "
        "sem ferramenta."
    )

    with open(CAMINHO, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(partes))
    print(f"Transcrição salva em {CAMINHO}")


if __name__ == "__main__":
    asyncio.run(main())
