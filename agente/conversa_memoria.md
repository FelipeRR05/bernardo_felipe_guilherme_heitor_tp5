# Memória persistente do agente (SQLiteSession)

Demonstração de que o histórico persiste entre execuções do programa (banco memoria_agente.db).

## Execução 1

- Memória antes: 0 mensagens | depois: 12

**Cliente:** Oi, meu nome é João e meu chamado é sobre um reembolso.

**Agente:** Intenção: reembolso. Chamado deve ser encaminhado para a fila **financeiro**.

## Execução 2 (programa reiniciado)

- Memória antes: 12 mensagens | depois: 15

**Cliente:** Qual é o meu nome e sobre o que era o chamado?

**Agente:** Seu nome é João e o chamado era sobre um reembolso.
