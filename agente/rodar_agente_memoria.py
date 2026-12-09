import asyncio
import datetime
import sys

from agents import Runner, SQLiteSession

from agente import construir_agente

BANCO = "memoria_agente.db"
SESSAO_ID = "cliente-joao"
CAMINHO_DA_CONVERSA = "conversa_memoria.md"

PADRAO_PRIMEIRA = (
    "Oi, meu nome é João e meu chamado é sobre um reembolso de um produto que chegou "
    "quebrado."
)
PADRAO_SEGUINTE = "Só confirmando: qual é o meu nome e sobre o que era o meu chamado?"


async def main() -> None:
    sessao = SQLiteSession(SESSAO_ID, BANCO)
    historico = await sessao.get_items()

    if len(sys.argv) > 1:
        mensagem = sys.argv[1]
    else:
        mensagem = PADRAO_PRIMEIRA if len(historico) == 0 else PADRAO_SEGUINTE

    print(f"Mensagens na memória antes deste turno: {len(historico)}")
    print(f"Cliente: {mensagem}")

    agente = construir_agente()
    resultado = await Runner.run(agente, mensagem, session=sessao)
    print(f"Agente: {resultado.final_output}\n")

    depois = await sessao.get_items()
    print(f"Mensagens na memória depois deste turno: {len(depois)}")

    with open(CAMINHO_DA_CONVERSA, "a", encoding="utf-8") as arquivo:
        arquivo.write(
            f"\n## Execução em {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
            f"- Memória antes: {len(historico)} mensagens | depois: {len(depois)}\n\n"
            f"**Cliente:** {mensagem}\n\n"
            f"**Agente:** {resultado.final_output}\n"
        )


if __name__ == "__main__":
    asyncio.run(main())
