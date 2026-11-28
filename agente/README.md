# Agente de triagem de intenção

Agente construído com o **OpenAI Agents SDK**. Ele lê a mensagem de um cliente, usa a ferramenta
`classificar_intencao` (que chama a rota `POST /classify` da nossa API) e diz para a equipe qual é
a intenção e para qual fila o chamado vai.

O LLM é servido pelo **Groq**, que tem um endpoint compatível com a API da OpenAI, então o próprio
Agents SDK conversa com ele.

## Arquivos

| Arquivo            | O que é                                                              |
| ------------------ | -------------------------------------------------------------------- |
| `agente.py`        | monta o `Agent`, a `@function_tool` e o modelo do Groq               |
| `rodar_agente.py`  | roda uma conversa de 3 turnos e salva a transcrição em `conversa.md` |
| `conversa.md`      | transcrição da conversa de demonstração                              |
| `.env.example`     | modelo das variáveis de ambiente                                     |
| `requirements.txt` | dependências do agente                                               |

## Como rodar

1. **Suba a API** (noutro terminal, dentro de `fastapi/`), porque a ferramenta chama o `/classify`:

   ```bash
   uvicorn main:app
   ```

2. **Instale as dependências do agente** e configure a chave:

   ```bash
   cd agente
   pip install -r requirements.txt
   cp .env.example .env
   ```

   A chave gratuita sai em https://console.groq.com.

3. **Rode a conversa de 3 turnos:**

   ```bash
   python rodar_agente.py
   ```

   O script imprime os 3 turnos e salva a transcrição em `conversa.md`.

## Observações

- As mensagens dos clientes estão em inglês, porque o classificador foi treinado no dataset em
  inglês. O agente responde em português para a equipe.
- O classificador fica no nível do acaso (seção 4 do notebook), então a intenção prevista nem
  sempre é a correta. O que o agente demonstra é o ciclo completo: reconhecer a mensagem, chamar a
  ferramenta de classificação e rotear o chamado.
