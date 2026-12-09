# Agente de triagem de intenção

Agente construído com o **OpenAI Agents SDK**. Ele lê a mensagem de um cliente, usa a ferramenta
`classificar_intencao` (que chama a rota `POST /classify` da nossa API) e diz para a equipe qual é
a intenção e para qual fila o chamado vai.

No TP5 o agente ganhou três coisas: uma **ferramenta nova** (`buscar_predicao`, com input tipado por
Pydantic), **memória persistente** entre execuções (`SQLiteSession`) e demonstrações de
`tool_use_behavior` e `tool_choice`.

O LLM é servido pelo **Groq**, que tem um endpoint compatível com a API da OpenAI, então o próprio
Agents SDK conversa com ele.

## Arquivos

| Arquivo                   | O que é                                                                     |
| ------------------------- | --------------------------------------------------------------------------- |
| `agente.py`               | monta o `Agent`, as duas `@function_tool` e o modelo do Groq                |
| `rodar_agente.py`         | roda a conversa de 3 turnos e salva a transcrição em `conversa.md` (TP4)     |
| `rodar_agente_memoria.py` | demonstra a memória persistente com `SQLiteSession` (TP5)                    |
| `demo_tool_behavior.py`   | demonstra `tool_use_behavior` e `tool_choice` (TP5)                          |
| `conversa.md`             | transcrição da conversa de demonstração do TP4                              |
| `.env.example`            | modelo das variáveis de ambiente                                            |
| `requirements.txt`        | dependências do agente                                                       |

## As duas ferramentas

- **`classificar_intencao(texto)`** — chama `POST /classify` e devolve a intenção prevista e a
  probabilidade (TP4).
- **`buscar_predicao(entrada)`** — chama `GET /predictions/{id}` e devolve os dados de uma predição
  já salva. O input é um modelo Pydantic (`BuscaDePredicao`), com `predicao_id: int` validado
  (`>= 1`). Como a rota confere o dono, a ferramenta só devolve predições do próprio usuário; para
  as outras, a API responde 404 e a ferramenta avisa que não encontrou (TP5).

## Como rodar

1. **Suba a API** (noutro terminal, dentro de `fastapi/`), porque as ferramentas chamam a API:

   ```bash
   uvicorn main:app
   ```

2. **Instale as dependências do agente** e configure a chave:

   ```bash
   cd agente
   pip install -r requirements.txt
   cp .env.example .env     # e preencha a GROQ_API_KEY (chave gratuita em https://console.groq.com)
   ```

3. **Conversa de 3 turnos (TP4):**

   ```bash
   python rodar_agente.py
   ```

### Memória persistente entre execuções (TP5)

O `rodar_agente_memoria.py` guarda o histórico no arquivo `memoria_agente.db` (SQLite). Como é um
arquivo em disco, a memória sobrevive ao fim do programa. Para ver isso, rode duas vezes, com o
programa reiniciando entre uma e outra:

```bash
# 1ª execução - estabelece o contexto
python rodar_agente_memoria.py "Oi, meu nome é João e meu chamado é sobre um reembolso de um produto que chegou quebrado."

# 2ª execução (programa reiniciado) - o agente lembra
python rodar_agente_memoria.py "Só confirmando: qual é o meu nome e sobre o que era o meu chamado?"
```

Na segunda execução o agente responde o nome e o assunto corretos, provando que o histórico
persistiu. O script imprime quantas mensagens havia na memória antes e depois de cada turno e
acrescenta a transcrição em `conversa_memoria.md`. Para começar do zero, apague o `memoria_agente.db`.

### tool_use_behavior e tool_choice (TP5)

```bash
python demo_tool_behavior.py
```

O script roda a mesma entrada em quatro configurações e salva a comparação em `demo_tool_behavior.md`:

- **`run_llm_again` (padrão)** — o agente chama a ferramenta e depois o LLM escreve a resposta final.
- **`stop_on_first_tool`** — o agente encerra o ciclo assim que a primeira ferramenta roda e devolve
  a saída crua dela, sem uma segunda passada do LLM.
- **`tool_choice="required"`** — obriga o modelo a usar a ferramenta numa mensagem de suporte.
- **`tool_choice="none"`** — proíbe a ferramenta; o modelo responde sozinho.
- **`tool_choice` auto (padrão)** — num cumprimento, o modelo responde direto, sem ferramenta.

> O `openai/gpt-oss-20b` é um modelo de raciocínio e pode recusar forçar uma ferramenta num contexto
> onde acha que ela não cabe; por isso o script força com `required` numa mensagem de suporte e usa
> `none` para demonstrar a supressão (sempre aceito). Cada cenário roda com try/except, então uma
> recusa do provedor é registrada em vez de derrubar a demonstração.

## Observações

- As mensagens dos clientes estão em inglês, porque o classificador foi treinado no dataset em
  inglês. O agente responde em português para a equipe.
- O classificador fica no nível do acaso (seção 4 do notebook), então a intenção prevista nem
  sempre é a correta. O que o agente demonstra é o ciclo completo: reconhecer a mensagem, chamar a
  ferramenta certa e rotear o chamado.
