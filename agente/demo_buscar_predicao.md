# Demonstração da ferramenta adicional `buscar_predicao`

- Gerado em: 2026-12-08 22:52
- Modelo: `openai/gpt-oss-20b` (Groq, via OpenAI Agents SDK)
- Predição criada para o teste: `id=4` (via `POST /predict`, do próprio usuário)
- Ferramenta exercida: `buscar_predicao(entrada: BuscaDePredicao)`, input tipado por Pydantic (`predicao_id: int >= 1`), chama `GET /predictions/{id}`.

### 1. ID existente - o agente chama a ferramenta e devolve os dados

**Equipe:** Me passa os detalhes da predição número 4, por favor.

- Ferramentas chamadas pelo agente: `buscar_predicao`
  - `buscar_predicao(predicao_id=4)` -> intenção: Technical issue
**Agente:** **Intenção:** Suporte técnico (defeito).  
**Fila:** Suporte técnico.

### 2. ID inexistente - a ferramenta trata o 404 sem vazar dados de outro usuário

**Equipe:** E a predição número 999999? Me dá os detalhes dela.

- Ferramentas chamadas pelo agente: `buscar_predicao`
  - `buscar_predicao(predicao_id=999999)` -> intenção: não encontrada
**Agente:** Intenção: Solicitar detalhes de uma predição específica.  
Resposta: “Predição 999999 não encontrada (não existe ou não pertence a este usuário).”

## Verificação

- `buscar_predicao` foi chamada pelo agente nesta execução: **sim**.
- A chamada partiu do próprio ciclo de raciocínio do agente (o LLM escolheu a ferramenta a partir da instrução), não de uma chamada direta no código.
