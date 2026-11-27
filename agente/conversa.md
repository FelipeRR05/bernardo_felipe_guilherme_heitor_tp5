# Conversa de demonstração do agente

> **Atenção:** esta transcrição foi gerada numa verificação offline, com um modelo local no lugar
> do Groq, só para confirmar que o agente funciona. As chamadas da ferramenta e as classificações
> são reais. Para a entrega, regenere este arquivo com o Groq rodando `python rodar_agente.py` com a
> `GROQ_API_KEY` configurada (veja o README). A resposta do LLM de verdade substitui a de baixo.

- Modelo: verificação offline (substituir pelo `llama-3.3-70b-versatile` do Groq)
- Ferramenta usada pelo agente: `classificar_intencao`, que chama `POST /classify`

## Turno 1

**Cliente:** My device stopped working after the last update and I need technical help.

**Ferramenta `classificar_intencao`:** texto "My device stopped working after the last update and I need technical help." -> Technical issue (probabilidade 0.38)

**Agente:** Entendi o seu pedido. Isso é um caso de Technical issue, então vou encaminhar para a equipe de suporte técnico. Posso ajudar em mais alguma coisa?

## Turno 2

**Cliente:** Please cancel my account, I no longer want to keep the service.

**Ferramenta `classificar_intencao`:** texto "Please cancel my account, I no longer want to keep the service." -> Cancellation request (probabilidade 0.39)

**Agente:** Entendi o seu pedido. Isso é um caso de Cancellation request, então vou encaminhar para a equipe de retenção. Posso ajudar em mais alguma coisa?

## Turno 3

**Cliente:** I need a refund because the item arrived broken.

**Ferramenta `classificar_intencao`:** texto "I need a refund because the item arrived broken." -> Refund request (probabilidade 0.62)

**Agente:** Entendi o seu pedido. Isso é um caso de Refund request, então vou encaminhar para a equipe de financeiro. Posso ajudar em mais alguma coisa?
