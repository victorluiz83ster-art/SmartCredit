import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

# .../SmartCredit/backend/ml -> parents[2] é .../SmartCredit
ROOT_DIR = Path(__file__).resolve().parents[2]
ML_DIR = Path(__file__).resolve().parent
MODELOS_TESTE_DIR = ML_DIR / "modelos_teste"

GERMAN_ORIGINAL_CSV = ROOT_DIR / "dataset" / "german_credit_original.csv"
CSV_RAIZ = ROOT_DIR / "dataset" / "dados_credito.csv"
GERMAN_LOCAL = ML_DIR / "german.data"
MODEL_PRINCIPAL_OUT = ML_DIR / "modelo_credito.joblib"
METRICAS_OUT = ML_DIR / "metricas_modelos.json"

GERMAN_COLUMNS = [
    "status_conta",
    "duracao_meses",
    "historico_credito",
    "proposito",
    "valor_credito",
    "poupanca_investimentos",
    "tempo_emprego_atual",
    "taxa_parcelamento",
    "estado_civil_sexo",
    "outros_devedores_fiadores",
    "tempo_residencia_atual",
    "patrimonio",
    "idade_anos",
    "outros_planos_parcelamento",
    "moradia",
    "qtd_creditos_existentes",
    "profissao",
    "qtd_dependentes",
    "telefone",
    "trabalhador_estrangeiro",
    "alvo",
]


def _normalizar_alvo(serie: pd.Series) -> pd.Series:
    valores_unicos = set(serie.dropna().unique().tolist())
    if valores_unicos in ({0, 1}, {0.0, 1.0}):
        return serie.astype(int)
    if valores_unicos.issubset({1, 2}) or valores_unicos.issubset({1.0, 2.0}):
        return serie.map({1: 0, 2: 1}).astype(int)
    normalizado = serie.astype(str).str.strip().str.lower()
    return normalizado.isin(
        ["1", "2", "bad", "ruim", "inadimplente", "risco", "alto", "default"]
    ).astype(int)


def _padronizar_coluna_alvo(df: pd.DataFrame) -> pd.DataFrame:
    if "alvo" not in df.columns:
        for candidato in ["inadimplente", "target", "risco", "default", "class", "y"]:
            if candidato in df.columns:
                df = df.rename(columns={candidato: "alvo"})
                break
        else:
            df = df.rename(columns={df.columns[-1]: "alvo"})
    df["alvo"] = _normalizar_alvo(df["alvo"])
    return df


def carregar_dados() -> tuple[pd.DataFrame, str]:
    # 1. Prioriza dataset/german_credit_original.csv (20 atributos alinhados ao model_service.py)
    if GERMAN_ORIGINAL_CSV.exists() and GERMAN_ORIGINAL_CSV.stat().st_size > 0:
        df = pd.read_csv(GERMAN_ORIGINAL_CSV, skipinitialspace=True)
        df = df.dropna(axis=1, how="all")
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
        if len(df) > 0:
            return _padronizar_coluna_alvo(df), str(GERMAN_ORIGINAL_CSV.relative_to(ROOT_DIR))

    # 2. Fallback local: german.data -> salva em dataset/german_credit_original.csv
    if GERMAN_LOCAL.exists() and GERMAN_LOCAL.stat().st_size > 0:
        df = pd.read_csv(GERMAN_LOCAL, sep=r"\s+", header=None, names=GERMAN_COLUMNS)
        df["alvo"] = _normalizar_alvo(df["alvo"])
        GERMAN_ORIGINAL_CSV.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(GERMAN_ORIGINAL_CSV, index=False, encoding="utf-8")
        return df, str(GERMAN_ORIGINAL_CSV.relative_to(ROOT_DIR))

    # 3. Fallback remoto: UCI Machine Learning Repository (Statlog German Credit Data)
    try:
        url = "https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/german/german.data"
        df = pd.read_csv(url, sep=r"\s+", header=None, names=GERMAN_COLUMNS)
        df["alvo"] = _normalizar_alvo(df["alvo"])
        GERMAN_ORIGINAL_CSV.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(GERMAN_ORIGINAL_CSV, index=False, encoding="utf-8")
        return df, str(GERMAN_ORIGINAL_CSV.relative_to(ROOT_DIR))
    except Exception:
        pass

    # 4. Último fallback: dataset/dados_credito.csv
    if CSV_RAIZ.exists() and CSV_RAIZ.stat().st_size > 0:
        df = pd.read_csv(CSV_RAIZ, skipinitialspace=True)
        df = df.dropna(axis=1, how="all")
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
        if len(df) > 0:
            return _padronizar_coluna_alvo(df), str(CSV_RAIZ.relative_to(ROOT_DIR))

    raise FileNotFoundError("Nenhum dataset válido encontrado para treinamento.")


def construir_preprocessador(X: pd.DataFrame) -> ColumnTransformer:
    colunas_numericas = X.select_dtypes(include=[np.number]).columns.tolist()
    colunas_categoricas = [c for c in X.columns if c not in colunas_numericas]

    pipe_num = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    transformers = [("num", pipe_num, colunas_numericas)]

    if colunas_categoricas:
        pipe_cat = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]
        )
        transformers.append(("cat", pipe_cat, colunas_categoricas))

    return ColumnTransformer(transformers=transformers)


def definir_modelos() -> dict[str, tuple[str, object, dict]]:
    escalonadores = [StandardScaler(), MinMaxScaler()]
    return {
        "KNN": (
            "knn_german.joblib",
            KNeighborsClassifier(),
            {
                "prep__num__scaler": escalonadores,
                "clf__n_neighbors": [5, 9, 15, 21],
                "clf__weights": ["uniform", "distance"],
                "clf__p": [1, 2],
            },
        ),
        "Arvore de Decisao": (
            "arvore_decisao_german.joblib",
            DecisionTreeClassifier(random_state=42),
            {
                "clf__max_depth": [3, 5, 8, None],
                "clf__min_samples_split": [2, 10, 20],
                "clf__min_samples_leaf": [1, 5, 10],
            },
        ),
        "Naive Bayes": (
            "naive_bayes_german.joblib",
            GaussianNB(),
            {
                "prep__num__scaler": escalonadores,
                "clf__var_smoothing": np.logspace(-11, -7, 5),
            },
        ),
        "SVM": (
            "svm_german.joblib",
            SVC(probability=True, random_state=42),
            {
                "prep__num__scaler": escalonadores,
                "clf__C": [0.1, 1.0, 10.0],
                "clf__kernel": ["rbf", "linear"],
                "clf__gamma": ["scale", "auto"],
            },
        ),
        "Regressao Logistica": (
            "regressao_logistica_german.joblib",
            LogisticRegression(max_iter=2000, random_state=42),
            {
                "prep__num__scaler": escalonadores,
                "clf__C": [0.01, 0.1, 1.0, 10.0],
                "clf__penalty": ["l2"],
                "clf__solver": ["lbfgs"],
            },
        ),
    }


def main() -> None:
    MODELOS_TESTE_DIR.mkdir(parents=True, exist_ok=True)

    df, fonte_dados = carregar_dados()
    X = df.drop(columns=["alvo"])
    y = df["alvo"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    preprocessador = construir_preprocessador(X_train)
    modelos = definir_modelos()

    resultados = []
    melhor_nome = None
    melhor_pipeline = None
    melhor_auc = -1.0

    for nome, (nome_arquivo, estimador, grid) in modelos.items():
        pipe = Pipeline(
            steps=[
                ("prep", preprocessador),
                ("clf", estimador),
            ]
        )

        grid_search = GridSearchCV(
            estimator=pipe,
            param_grid=grid,
            cv=cv,
            scoring="roc_auc",
            n_jobs=-1,
        )
        grid_search.fit(X_train, y_train)

        melhor_est = grid_search.best_estimator_
        y_pred = melhor_est.predict(X_test)
        y_proba = melhor_est.predict_proba(X_test)[:, 1]

        auc = roc_auc_score(y_test, y_proba)
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)

        params_serializaveis = {
            k: (type(v).__name__ if not isinstance(v, (int, float, str, bool, type(None))) else v)
            for k, v in grid_search.best_params_.items()
        }

        caminho_modelo_teste = MODELOS_TESTE_DIR / nome_arquivo
        joblib.dump(
            {
                "modelo_nome": nome,
                "pipeline": melhor_est,
                "colunas_entrada": list(X.columns),
                "melhores_parametros": params_serializaveis,
            },
            caminho_modelo_teste,
        )

        registro = {
            "modelo": nome,
            "fonte_dados": fonte_dados,
            "arquivo_teste": str(caminho_modelo_teste.relative_to(ROOT_DIR)),
            "cv_roc_auc": round(float(grid_search.best_score_), 4),
            "test_roc_auc": round(float(auc), 4),
            "test_acuracia": round(float(acc), 4),
            "test_precisao": round(float(prec), 4),
            "test_revocacao": round(float(rec), 4),
            "test_f1": round(float(f1), 4),
            "melhores_parametros": params_serializaveis,
        }
        resultados.append(registro)

        if auc > melhor_auc:
            melhor_auc = auc
            melhor_nome = nome
            melhor_pipeline = melhor_est

    df_res = pd.DataFrame(resultados).sort_values(by="test_roc_auc", ascending=False)
    print(f"\n=== COMPARATIVO DOS 5 MODELOS ({fonte_dados}) ===")
    print(df_res.to_string(index=False))

    artefato_principal = {
        "modelo_nome": melhor_nome,
        "pipeline": melhor_pipeline,
        "colunas_entrada": list(X.columns),
        "fonte_dados": fonte_dados,
        "metricas_teste": resultados,
        "finalidade": (
            "Apoio acadêmico e demonstrativo à análise de risco com revisão humana, "
            "atenção a vieses algorítmicos e observância à LGPD."
        ),
    }
    joblib.dump(artefato_principal, MODEL_PRINCIPAL_OUT)
    METRICAS_OUT.write_text(
        json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"\nMelhor modelo selecionado: {melhor_nome} (ROC-AUC teste: {melhor_auc:.4f})")
    print(f"Modelo principal atualizado em: {MODEL_PRINCIPAL_OUT}")
    print(f"5 modelos de teste salvos em: {MODELOS_TESTE_DIR}")


if __name__ == "__main__":
    main()