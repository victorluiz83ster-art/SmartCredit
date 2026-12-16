# %% [markdown]
# # SmartCredit — Análise de Dados e Previsão de Risco de Crédito
# **Pós-Graduação em Engenharia de Software — PUC-Rio Digital**
# **Sprint:** Qualidade de Software, Segurança e Sistemas Inteligentes
#
# ## 1. Conhecendo o projeto e os dados utilizados
# O **SmartCredit** é um projeto acadêmico que busca demonstrar como técnicas de Machine Learning podem ajudar na análise de risco de crédito.
# A proposta é desenvolver uma aplicação que utilize informações financeiras e características dos solicitantes para identificar possíveis situações de inadimplência. O sistema tem finalidade exclusivamente **acadêmica e demonstrativa**. Portanto, seus resultados devem ser interpretados como apoio à análise, sempre com **revisão humana obrigatória**.
#
# Para desenvolver essa etapa, utilizamos o dataset *Statlog (German Credit Data)*, disponível no repositório UCI Machine Learning (ID 144).
# A base possui **1.000 registros históricos**, **20 atributos** e uma variável-alvo que identifica a classificação de risco de crédito:
# - `0`: bom pagador;
# - `1`: mau pagador ou registro classificado como maior risco de crédito.
#
# O notebook carrega os dados preferencialmente do repositório público do projeto no GitHub (`raw.githubusercontent.com`). Caso não consiga acessar essa fonte, tenta utilizar o arquivo disponível localmente e, por último, consulta a base original disponibilizada pelo UCI.

# %% [markdown]
# ## 2. Importação das bibliotecas e preparação do ambiente
# Nesta primeira etapa, reunimos as bibliotecas necessárias para trabalhar com os dados, construir os modelos de classificação e avaliar os resultados.
# Também utilizamos ferramentas para criar gráficos e visualizar melhor as informações presentes no dataset. Para facilitar a leitura, adotamos o estilo `whitegrid` do Seaborn.

# %%
from pathlib import Path
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    RocCurveDisplay,
    accuracy_score,
    classification_report,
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

# Garante compatibilidade de display() tanto no Jupyter/Colab quanto no Python puro
try:
    from IPython.display import display  # type: ignore
except ImportError:
    display = print

sns.set_theme(style="whitegrid")

# %% [markdown]
# ### Onde encontrar o dataset
# O código abaixo define as fontes utilizadas para carregar os dados e os nomes das 20 colunas + alvo (`alvo`) para organizar os dados originais do UCI.

# %%
# Substitua <SEU-USUARIO> pelo seu usuário real do GitHub depois de publicar o projeto.
GITHUB_RAW_URL = (
    "https://raw.githubusercontent.com/<SEU-USUARIO>/SmartCredit/main/dataset/german_credit_original.csv"
)

UCI_FALLBACK_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/german/german.data"
)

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


def _normalizar_alvo_german(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "alvo" in df.columns:
        valores_unicos = set(df["alvo"].dropna().unique())
        if valores_unicos == {1, 2}:
            df["alvo"] = df["alvo"].map({1: 0, 2: 1})
    return df

# %% [markdown]
# ### Carregamento dos dados
# Para evitar depender de uma única fonte, criamos a função `carregar_dataset()`.
# Ela tenta encontrar o arquivo no GitHub, depois verifica se existe uma cópia local e, caso nenhuma dessas opções funcione, utiliza o endereço original do UCI.

# %%
def carregar_dataset() -> tuple[pd.DataFrame, str]:
    if "<SEU-USUARIO>" not in GITHUB_RAW_URL:
        try:
            df = pd.read_csv(GITHUB_RAW_URL)
            if len(df) > 0 and "alvo" in df.columns:
                df = _normalizar_alvo_german(df)
                return df, f"GitHub Raw ({GITHUB_RAW_URL})"
        except Exception:
            pass

    base_dir = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path("..")
    local_csv = base_dir / "dataset" / "german_credit_original.csv"

    if local_csv.exists() and local_csv.stat().st_size > 0:
        df_local = pd.read_csv(local_csv)
        if "alvo" in df_local.columns:
            df_local = _normalizar_alvo_german(df_local)
            return df_local, f"Arquivo Local ({local_csv})"

    df_uci = pd.read_csv(
        UCI_FALLBACK_URL,
        sep=r"\s+",
        header=None,
        names=GERMAN_COLUMNS,
    )
    df_uci["alvo"] = df_uci["alvo"].map({1: 0, 2: 1})
    return df_uci, f"UCI Repository Fallback ({UCI_FALLBACK_URL})"


df, origem_dados = carregar_dataset()

print(f"Fonte carregada: {origem_dados}")
print(f"Dimensões do dataset: {df.shape[0]} linhas x {df.shape[1]} colunas")
display(df.head())

# %% [markdown]
# ## 3. Análise exploratória dos dados (EDA)
# Antes de iniciar o treinamento, verificamos se existem valores ausentes, observamos como as classes estão distribuídas e analisamos estatísticas descritivas e gráficos comparativos de valor de crédito e duração contratual.

# %%
print("Total de valores ausentes:", int(df.isnull().sum().sum()))

print("\nDistribuição da variável-alvo:")
print(
    df["alvo"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
    .astype(str) + "%"
)

fig, axes = plt.subplots(1, 3, figsize=(16, 4))

sns.countplot(
    data=df,
    x="alvo",
    hue="alvo",
    palette="Set2",
    legend=False,
    ax=axes[0],
)
axes[0].set_title("Distribuição das classes")
axes[0].set_xlabel("Classe (0 = Bom pagador | 1 = Maior risco)")

sns.boxplot(
    data=df,
    x="alvo",
    y="valor_credito",
    hue="alvo",
    palette="Set2",
    legend=False,
    ax=axes[1],
)
axes[1].set_title("Valor do crédito por classe")

sns.boxplot(
    data=df,
    x="alvo",
    y="duracao_meses",
    hue="alvo",
    palette="Set2",
    legend=False,
    ax=axes[2],
)
axes[2].set_title("Duração dos contratos por classe")

plt.tight_layout()
plt.show()

display(df.describe().T[["count", "mean", "std", "min", "50%", "max"]])

# %% [markdown]
# ## 4. Preparação dos dados para o treinamento
# Separamos as variáveis de entrada (`X`) da variável-alvo (`y`) e dividimos a base de forma estratificada em **80% para treinamento** e **20% para teste** (`random_state=42`).
#
# ### Tratamento das variáveis numéricas e categóricas
# * **Numéricas:** imputação pela mediana (`SimpleImputer`) e escalonamento (`StandardScaler` / `MinMaxScaler`).
# * **Categóricas:** imputação pela categoria mais frequente e codificação `OneHotEncoder(handle_unknown="ignore")`.
#
# O uso de `ColumnTransformer` dentro de um `Pipeline` evita vazamento de dados (*data leakage*) do conjunto de teste durante o treinamento.

# %%
X = df.drop(columns=["alvo"])
y = df["alvo"].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    stratify=y,
    random_state=42,
)

colunas_numericas = X_train.select_dtypes(include=[np.number]).columns.tolist()
colunas_categoricas = [
    coluna for coluna in X_train.columns if coluna not in colunas_numericas
]

preprocessador = ColumnTransformer(
    transformers=[
        (
            "num",
            Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                ]
            ),
            colunas_numericas,
        ),
        (
            "cat",
            Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="most_frequent")),
                    (
                        "onehot",
                        OneHotEncoder(
                            handle_unknown="ignore",
                            sparse_output=False,
                        ),
                    ),
                ]
            ),
            colunas_categoricas,
        ),
    ]
)

# %% [markdown]
# ## 5. Treinamento e comparação dos algoritmos
# Comparamos cinco algoritmos de classificação supervisionada utilizando **`GridSearchCV`** e validação cruzada estratificada de 5 partições (**`StratifiedKFold`**), orientada pela métrica **ROC-AUC**:
# 1. **KNN (*K-Nearest Neighbors*)**: classifica um registro pela proximidade com vizinhos no espaço de atributos.
# 2. **Árvore de Decisão**: utiliza regras e divisões sucessivas com controle de profundidade (`max_depth`).
# 3. **Naive Bayes (*GaussianNB*)**: aplica probabilidades condicionais assumindo independência entre atributos.
# 4. **SVM (*Support Vector Machine*)**: busca hiperplanos de separação de margem máxima com kernels `rbf` e `linear`.
# 5. **Regressão Logística**: modelo linear regularizado utilizado como *baseline* interpretável.

# %%
escalonadores = [StandardScaler(), MinMaxScaler()]

modelos_candidatos = {
    "KNN": (
        KNeighborsClassifier(),
        {
            "prep__num__scaler": escalonadores,
            "clf__n_neighbors": [5, 9, 15, 21],
            "clf__weights": ["uniform", "distance"],
            "clf__p": [1, 2],
        },
    ),
    "Arvore de Decisao": (
        DecisionTreeClassifier(random_state=42),
        {
            "clf__max_depth": [3, 5, 8, None],
            "clf__min_samples_split": [2, 10, 20],
            "clf__min_samples_leaf": [1, 5, 10],
        },
    ),
    "Naive Bayes": (
        GaussianNB(),
        {
            "prep__num__scaler": escalonadores,
            "clf__var_smoothing": np.logspace(-11, -7, 5),
        },
    ),
    "SVM": (
        SVC(probability=True, random_state=42),
        {
            "prep__num__scaler": escalonadores,
            "clf__C": [0.1, 1.0, 10.0],
            "clf__kernel": ["rbf", "linear"],
            "clf__gamma": ["scale", "auto"],
        },
    ),
    "Regressao Logistica": (
        LogisticRegression(max_iter=2000, random_state=42),
        {
            "prep__num__scaler": escalonadores,
            "clf__C": [0.01, 0.1, 1.0, 10.0],
            "clf__penalty": ["l2"],
            "clf__solver": ["lbfgs"],
        },
    ),
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

resultados = []
pipelines_treinados = {}
melhores_parametros = {}

for nome, (estimador, param_grid) in modelos_candidatos.items():
    pipe = Pipeline(
        steps=[
            ("prep", preprocessador),
            ("clf", estimador),
        ]
    )

    grid = GridSearchCV(
        estimator=pipe,
        param_grid=param_grid,
        cv=cv,
        scoring="roc_auc",
        n_jobs=-1,
    )
    grid.fit(X_train, y_train)

    melhor_pipe = grid.best_estimator_
    pipelines_treinados[nome] = melhor_pipe
    melhores_parametros[nome] = grid.best_params_

    y_pred = melhor_pipe.predict(X_test)
    y_proba = melhor_pipe.predict_proba(X_test)[:, 1]

    resultados.append(
        {
            "Modelo": nome,
            "CV ROC-AUC": round(float(grid.best_score_), 4),
            "Teste ROC-AUC": round(float(roc_auc_score(y_test, y_proba)), 4),
            "Acuracia": round(float(accuracy_score(y_test, y_pred)), 4),
            "Precisao": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
            "Recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
            "F1-Score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        }
    )

df_resultados = pd.DataFrame(resultados).sort_values(
    by="Teste ROC-AUC",
    ascending=False,
)

print("\n=== COMPARAÇÃO DOS MODELOS ===")
display(df_resultados)

# %% [markdown]
# ## 6. Avaliação dos resultados
# Selecionamos o modelo com maior **ROC-AUC** no conjunto de teste e apresentamos as curvas ROC comparativas, a matriz de confusão e o relatório de classificação.
# No contexto do SmartCredit, o *recall* da classe de maior risco merece atenção especial para identificar casos potencialmente inadimplentes sem depender de uma única métrica isolada.

# %%
melhor_nome = df_resultados.iloc[0]["Modelo"]
melhor_pipeline = pipelines_treinados[melhor_nome]

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

for nome, pipe in pipelines_treinados.items():
    RocCurveDisplay.from_estimator(
        pipe,
        X_test,
        y_test,
        name=nome,
        ax=axes[0],
    )

axes[0].plot(
    [0, 1],
    [0, 1],
    "k--",
    label="Classificação aleatória (AUC = 0.50)",
)
axes[0].set_title("Comparação das curvas ROC")
axes[0].legend(loc="lower right")

ConfusionMatrixDisplay.from_estimator(
    melhor_pipeline,
    X_test,
    y_test,
    display_labels=["Bom pagador (0)", "Maior risco (1)"],
    cmap="Blues",
    ax=axes[1],
)
axes[1].set_title(f"Matriz de confusão — {melhor_nome}")

plt.tight_layout()
plt.show()

print(f"\nModelo selecionado: {melhor_nome}")
print("Melhores hiperparâmetros:", melhores_parametros[melhor_nome])
print("\nRelatório de classificação:")
print(
    classification_report(
        y_test,
        melhor_pipeline.predict(X_test),
        target_names=["Bom pagador", "Maior risco"],
        zero_division=0,
    )
)

# %% [markdown]
# ## 7. Salvamento do modelo treinado
# Exportamos o pipeline vencedor (`modelo_credito_colab.joblib`) na própria pasta do notebook para experimentação e auditoria, sem sobrescrever automaticamente o artefato em produção no backend (`backend/ml/modelo_credito.joblib`).

# %%
pasta_saida = (
    Path(__file__).resolve().parent
    if "__file__" in globals()
    else Path(".")
)

saida_notebook_joblib = pasta_saida / "modelo_credito_colab.joblib"

joblib.dump(
    {
        "modelo_nome": melhor_nome,
        "pipeline": melhor_pipeline,
        "colunas_entrada": list(X.columns),
        "melhores_parametros": melhores_parametros,
        "metricas_teste": resultados,
    },
    saida_notebook_joblib,
)

print("Modelo exportado com sucesso em:", saida_notebook_joblib.resolve())

# %% [markdown]
# ## 8. Análise dos resultados e limitações do projeto
# O desenvolvimento do SmartCredit permite experimentar diferentes algoritmos de classificação e observar como cada um se comporta diante de um problema de análise de risco de crédito, avaliando ROC-AUC, acurácia, precisão, recall e F1-score.
#
# ### Cuidados com o dataset
# O *German Credit Data* é uma base histórica de 1994 e não representa, necessariamente, o comportamento dos consumidores brasileiros atuais. Além disso, contém características demográficas que exigem atenção, pois podem reproduzir desigualdades e vieses presentes nos dados históricos. Por esse motivo, os resultados obtidos não devem ser interpretados como validação de desempenho para concessão de crédito no mercado real.
#
# ### Qualidade e segurança no desenvolvimento
# 1. **Uso responsável dos resultados (Art. 20 da LGPD):** O sistema tem finalidade estritamente acadêmica e demonstrativa. As classificações produzidas pelo modelo não devem ser utilizadas como decisões definitivas sobre concessão ou recusa de crédito sem revisão humana.
# 2. **Proteção e minimização de dados (Art. 6º, III da LGPD):** A aplicação trabalha exclusivamente com dados fictícios na demonstração. Em um cenário real, seria necessário aplicar minimização de dados, anonimização e controles de acesso rigorosos.
# 3. **Atenção a possíveis vieses:** Variáveis demográficas e características históricas podem influenciar os resultados de maneira injusta, exigindo auditoria de equidade e transparência antes de qualquer uso produtivo.
# 4. **Proteção do modelo treinado:** O arquivo `.joblib` armazena um objeto Python serializado. Como esse formato utiliza mecanismos de desserialização, o carregamento deve ser feito apenas a partir de arquivos confiáveis, versionados no próprio repositório e validados por testes automatizados (`PyTest`).
#
# ### Conclusão
# Com esse processo, o SmartCredit reúne as principais etapas de um fluxo de Machine Learning: carregamento reprodutível dos dados, análise exploratória, preparação das variáveis, treinamento, comparação dos algoritmos, avaliação dos resultados e exportação segura do modelo — integrando qualidade de software, segurança, privacidade e uso responsável de sistemas inteligentes.