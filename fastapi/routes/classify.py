"""Rota de classificação de intenção com o modelo treinado no TP4."""

from fastapi import APIRouter, Depends, status

from models.classification import ClassificationRequest, ClassificationResponse
from models.erro import ErroDeValidacaoResponse, ErroResponse
from models.user import User
from modelo_intencao import classificar
from security.oauth2 import usuario_autenticado

router = APIRouter(tags=["classify"])


@router.post(
    "/classify",
    response_model=ClassificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Classifica a intenção de um texto com o modelo treinado",
    description=(
        "Exige token JWT. Recebe o texto do chamado em JSON, passa pelo classificador "
        "treinado (CountVectorizer + LogisticRegression) e devolve a intenção prevista "
        "com a probabilidade dela. O modelo é carregado uma vez, na subida da API."
    ),
    responses={
        200: {"description": "Intenção classificada com sucesso."},
        401: {"model": ErroResponse, "description": "Token ausente, inválido ou expirado."},
        422: {
            "model": ErroDeValidacaoResponse,
            "description": (
                "Corpo inválido: texto vazio, acima de 5000 caracteres, ou com "
                "algum campo extra que não faz parte do modelo (extra='forbid')."
            ),
        },
    },
)
def classificar_intencao(
    dados: ClassificationRequest,
    usuario: User = Depends(usuario_autenticado),
) -> ClassificationResponse:
    """Classifica o texto e devolve a intenção e a probabilidade."""

    intencao, probabilidade = classificar(dados.texto)
    return ClassificationResponse(intencao=intencao, probabilidade=probabilidade)
