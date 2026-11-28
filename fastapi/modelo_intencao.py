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


_modelo = joblib.load(CAMINHO_DO_MODELO)


def classificar(texto: str) -> tuple[str, float]:

    probabilidades = _modelo.predict_proba([texto])[0]
    indice = probabilidades.argmax()
    intencao = _modelo.classes_[indice]
    return str(intencao), float(probabilidades[indice])
