import sys
from pathlib import Path
import joblib
import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.model_service import ModelService

MODELO_PATH = BACKEND_DIR / "ml" / "modelo_credito.joblib"
DATASET_PATH = ROOT_DIR / "dataset" / "german_credit_original.csv"

# Thresholds mínimos exigidos para aprovação e implantação do modelo
THRESHOLD_ROC_AUC = 0.72
THRESHOLD_ACURACIA = 0.70
THRESHOLD_RECALL = 0.35


def _carregar_dados_teste() -> tuple[pd.DataFrame, pd.Series]:
    assert DATASET_PATH.exists(), f"Dataset não encontrado em {DATASET_PATH}"
    df = pd.read_csv(DATASET_PATH, skipinitialspace=True)
    df = df.dropna(axis=1, how="all")
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

    coluna_alvo = "alvo" if "alvo" in df.columns else df.columns[-1]
    y = df[coluna_alvo]
    if set(y.dropna().unique()).issubset({1, 2}):
        y = y.map({1: 0, 2: 1})
    y = y.astype(int)
    X = df.drop(columns=[coluna_alvo])

    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )
    return X_test, y_test


def validar_thresholds_modelo(pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> dict:
    """Valida se o modelo atinge os thresholds mínimos de desempenho exigidos."""
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    auc = float(roc_auc_score(y_test, y_proba))
    acc = float(accuracy_score(y_test, y_pred))
    rec = float(recall_score(y_test, y_pred, zero_division=0))

    assert auc >= THRESHOLD_ROC_AUC, (
        f"Modelo reprovado: ROC-AUC ({auc:.4f}) abaixo do threshold ({THRESHOLD_ROC_AUC})."
    )
    assert acc >= THRESHOLD_ACURACIA, (
        f"Modelo reprovado: Acurácia ({acc:.4f}) abaixo do threshold ({THRESHOLD_ACURACIA})."
    )
    assert rec >= THRESHOLD_RECALL, (
        f"Modelo reprovado: Recall ({rec:.4f}) abaixo do threshold ({THRESHOLD_RECALL})."
    )
    return {"roc_auc": auc, "acuracia": acc, "recall": rec}


def test_arquivo_modelo_existe_e_carrega():
    """Garante que o artefato .joblib existe e contém o pipeline e as 20 colunas."""
    assert MODELO_PATH.exists(), f"Arquivo do modelo ausente em {MODELO_PATH}"
    artefato = joblib.load(MODELO_PATH)
    assert isinstance(artefato, dict) and "pipeline" in artefato
    assert len(artefato.get("colunas_entrada", [])) == 20


def test_modelo_atende_thresholds_desempenho():
    """Assegura que o modelo treinado atende aos limiares mínimos de desempenho."""
    artefato = joblib.load(MODELO_PATH)
    pipeline = artefato["pipeline"]
    colunas = artefato["colunas_entrada"]

    X_test, y_test = _carregar_dados_teste()
    metricas = validar_thresholds_modelo(pipeline, X_test[colunas], y_test)
    assert metricas["roc_auc"] >= THRESHOLD_ROC_AUC


def test_rejeita_modelo_abaixo_do_threshold():
    """Bloqueia a implantação de um modelo substituto sem poder preditivo."""
    X_test, y_test = _carregar_dados_teste()
    modelo_fraco = DummyClassifier(strategy="most_frequent")
    modelo_fraco.fit(X_test, y_test)

    with pytest.raises(AssertionError, match="Modelo reprovado"):
        validar_thresholds_modelo(modelo_fraco, X_test, y_test)


def test_integracao_model_service_predicao():
    """Valida a predição do ModelService usando atributos fictícios do German Credit."""
    ModelService.carregar_modelo(forcar_recarga=True)
    status = ModelService.status_modelo()
    assert status["carregado"] is True
    assert status["qtd_atributos_esperados"] == 20

    prob_risco, origem = ModelService.estimar_probabilidade_risco(
        {
            "status_conta": "A14",
            "duracao_meses": 12,
            "historico_credito": "A32",
            "valor_credito": 3000.0,
            "idade_anos": 38,
        }
    )

    assert origem == "modelo_joblib_german"
    assert 0.01 <= prob_risco <= 0.99