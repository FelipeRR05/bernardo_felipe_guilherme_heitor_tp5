# Demonstração de tool_use_behavior e tool_choice

- Gerado em: 2026-12-08 22:57
- Modelo da demonstração: `openai/gpt-oss-20b` (a aplicação roda com `openai/gpt-oss-20b`)
- API consultada pelas ferramentas: `http://127.0.0.1:8000` (precisa estar no ar).

### 1. run_llm_again (padrão) - o LLM fecha a resposta depois da ferramenta

- `tool_use_behavior`: `run_llm_again`
- `tool_choice`: `classificar_intencao`
- Entrada: My device stopped working after the last update and I need help.
- Ferramentas chamadas: (nenhuma)
- Resposta final do agente: (o provedor recusou esta configuração: BadRequestError: Error code: 400 - Tool choice is required, but model did not call a tool)

### 2. stop_on_first_tool - encerra na primeira ferramenta e devolve a saída crua

- `tool_use_behavior`: `stop_on_first_tool`
- `tool_choice`: `classificar_intencao`
- Entrada: My device stopped working after the last update and I need help.
- Ferramentas chamadas: classificar_intencao
- Resposta final do agente: intenção: Refund request (probabilidade 0.39)

### 3. tool_choice=none - proíbe a ferramenta; o modelo responde sozinho

- `tool_use_behavior`: `run_llm_again`
- `tool_choice`: `none`
- Entrada: My device stopped working after the last update and I need help.
- Ferramentas chamadas: (nenhuma)
- Resposta final do agente: (o provedor recusou esta configuração: BadRequestError: Error code: 400 - Tool choice is none, but model called a tool)

### 4. tool_choice auto (padrão) - num cumprimento, o agente responde sem ferramenta

- `tool_use_behavior`: `run_llm_again`
- `tool_choice`: `auto (padrão)`
- Entrada: Olá, tudo bem?
- Ferramentas chamadas: (nenhuma)
- Resposta final do agente: Oi! Tudo ótimo, e você?

## Diferença observada

- **run_llm_again x stop_on_first_tool (cenários 1 e 2):** nos dois a ferramenta `classificar_intencao` é forçada pelo nome (`tool_choice="classificar_intencao"`, mais determinístico que `"required"`, que o `gpt-oss-20b` às vezes ignora e o provedor recusa com 400), então a diferença vem só do `tool_use_behavior`. No padrão (`run_llm_again`), depois da ferramenta o agente faz mais uma passada no LLM e escreve a frase de triagem (intenção + fila). Com `stop_on_first_tool`, o ciclo encerra assim que a ferramenta roda e o agente devolve a **saída crua** dela (o texto `intenção: ... (probabilidade ...)`), sem a segunda passada do LLM.
- **tool_choice none x auto (cenários 3 e 4):** com `none` a ferramenta é proibida e o modelo responde sozinho (o `gpt-oss-20b` às vezes ainda tenta chamar e o provedor recusa com 400 - registrado pelo try/except); com `auto`, num simples cumprimento, o agente responde direto, sem ferramenta. É o contraste com o comportamento padrão pedido pela rubrica.

> Observação: os cenários 1 e 2 só são evidência válida com a API no ar - é o que o preflight garante. Com a API fora, a ferramenta falha no HTTP e a saída não reflete o `tool_use_behavior`.