"""Carrega o classificador de intenção treinado e faz as previsões.

O modelo (pipeline CountVectorizer + LogisticRegression) é treinado na seção 4 do
notebook eda/eda_tp3.ipynb e salvo em modelo/classificador_intencao.joblib. Ele é
carregado uma única vez, quando este módulo é importado, ou seja, na subida da API.
"""

from pathlib import Path

import joblib

CAMINHO_DO_MODELO = (
    Path(__file__).resolve().parent / "modelo" / "classificador_intencao.joblib"
)

if not CAMINHO_DO_MODELO.exists():
    raise RuntimeError(
        "Modelo não encontrado em "
        f"{CAMINHO_DO_MODELO}. Rode a seção 4 do notebook eda/eda_tp3.ipynb "
        "para treinar e salvar o classificador."
    )

# Carregado uma vez só, na importação do módulo (subida da API).
_modelo = joblib.load(CAMINHO_DO_MODELO)


def classificar(texto: str) -> tuple[str, float]:
    """Recebe um texto e devolve a intenção prevista e a probabilidade dela."""

    probabilidades = _modelo.predict_proba([texto])[0]
    indice = probabilidades.argmax()
    intencao = _modelo.classes_[indice]
    return str(intencao), float(probabilidades[indice])
