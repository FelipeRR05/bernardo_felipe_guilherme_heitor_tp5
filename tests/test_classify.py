"""Testes da rota POST /classify (classificador de intenção do TP4)."""

from fastapi.testclient import TestClient

from conftest import token_de

INTENCOES = {
    "Billing inquiry",
    "Cancellation request",
    "Product inquiry",
    "Refund request",
    "Technical issue",
}


def test_classify_sem_token_e_recusado(client: TestClient):
    resposta = client.post("/classify", json={"texto": "Quero meu dinheiro de volta"})

    assert resposta.status_code == 401
    assert resposta.json() == {"detail": "Token ausente, inválido ou expirado"}


def test_classify_devolve_intencao_e_probabilidade(client: TestClient):
    resposta = client.post(
        "/classify",
        json={"texto": "I was charged twice and I want a refund"},
        headers=token_de(client, "admin"),
    )

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["intencao"] in INTENCOES
    assert 0.0 <= corpo["probabilidade"] <= 1.0


def test_classify_texto_vazio_e_rejeitado_com_422(client: TestClient):
    resposta = client.post(
        "/classify", json={"texto": ""}, headers=token_de(client, "admin")
    )

    assert resposta.status_code == 422
    assert resposta.json()["detail"][0]["campo"] == "body.texto"


def test_classify_campo_extra_e_rejeitado_com_422(client: TestClient):
    resposta = client.post(
        "/classify",
        json={"texto": "Meu produto não liga", "campo_extra": "x"},
        headers=token_de(client, "admin"),
    )

    assert resposta.status_code == 422
    assert resposta.json()["detail"][0]["tipo"] == "extra_forbidden"
