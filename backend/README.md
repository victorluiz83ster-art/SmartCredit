# SmartCredit — Backend

O backend do **SmartCredit** é responsável por disponibilizar a API que conecta a aplicação às funcionalidades de autenticação, gerenciamento de solicitantes e análise de risco de crédito com Machine Learning.

O projeto foi desenvolvido em Python com Flask e utiliza modelos de classificação para analisar informações de crédito e estimar o risco de inadimplência.

A proposta é demonstrar como técnicas de Inteligência Artificial podem ser aplicadas em um sistema de análise de crédito, oferecendo informações que auxiliem a tomada de decisão.

## Tecnologias utilizadas

- **Python:** linguagem utilizada no desenvolvimento do backend.
- **Flask:** framework responsável pela construção da API REST.
- **SQLite3:** tecnologia de banco de dados utilizada conforme a implementação da aplicação.
- **Scikit-Learn:** biblioteca utilizada no desenvolvimento e treinamento dos modelos de Machine Learning.
- **Joblib:** utilizado para salvar e carregar os modelos treinados.
- **NumPy e Pandas:** utilizados no processamento e na manipulação dos dados.
- **Pytest:** utilizado na execução de testes automatizados.

## Estrutura do backend

A organização dos arquivos está dividida em módulos, facilitando a manutenção e a separação das responsabilidades da aplicação.

```text
backend/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   └── database.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── analise.py
│   │   ├── auth.py
│   │   └── solicitantes.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── credit_service.py
│       └── model_service.py
│
├── database/
│
├── ml/
│   ├── modelos_teste/
│   │   ├── arvore_decisao_german.joblib
│   │   ├── knn_german.joblib
│   │   ├── naive_bayes_german.joblib
│   │   ├── regressao_logistica_german.joblib
│   │   └── svm_german.joblib
│   │
│   ├── metricas_modelos.json
│   ├── modelo_credito.joblib
│   └── treinar_modelos.py
│
├── tests/
│   └── test_modelo.py
│
├── README.md
└── requirements.txt
```

## Organização dos módulos

### app/

Contém os principais componentes da aplicação.

- **main.py:** ponto de entrada do backend, responsável pela inicialização da aplicação Flask.
- **core/:** reúne configurações e recursos centrais, incluindo o módulo de conexão com o banco de dados.
- **routes/:** concentra as rotas da API:
  - `auth.py`: rotas relacionadas à autenticação.
  - `solicitantes.py`: rotas de gerenciamento dos solicitantes.
  - `analise.py`: rotas relacionadas à análise de risco de crédito.
- **services/:** concentra a lógica de negócio e os serviços utilizados pela aplicação:
  - `credit_service.py`: serviços relacionados à análise de crédito.
  - `model_service.py`: serviços responsáveis pela integração com os modelos de Machine Learning.

### database/

Pasta mantida na estrutura local do projeto, contendo o arquivo `smartcredit.db`.

Esse banco não será utilizado no fluxo atual do MVP e, portanto, não faz parte dos recursos ativos da aplicação. O arquivo é preservado localmente, mas não será publicado no repositório do GitHub.

### ml/

Reúne os arquivos relacionados ao desenvolvimento, treinamento e utilização dos modelos de Machine Learning.

- **treinar_modelos.py:** script utilizado no treinamento dos modelos de classificação.
- **modelo_credito.joblib:** arquivo do modelo de Machine Learning utilizado pela aplicação.
- **metricas_modelos.json:** arquivo com os resultados das métricas de avaliação dos modelos.
- **modelos_teste/:** contém os modelos desenvolvidos para comparação durante a etapa experimental.

Os modelos de teste incluem:

- Árvore de Decisão;
- K-Nearest Neighbors (KNN);
- Naive Bayes;
- Regressão Logística;
- Support Vector Machine (SVM).

Os arquivos dos modelos são armazenados no formato `.joblib`.

### tests/

Contém os testes automatizados do projeto.

- **test_modelo.py:** arquivo destinado aos testes relacionados ao modelo de Machine Learning.

## Machine Learning

O SmartCredit utiliza técnicas de classificação para estimar o risco de inadimplência a partir de informações relacionadas ao perfil de crédito.

O desenvolvimento experimental considera o dataset **Statlog German Credit Data**, disponibilizado pelo UCI Machine Learning Repository.

O dataset utilizado na etapa experimental fica organizado na pasta `dataset/`, localizada na raiz do projeto, separadamente do backend. Os arquivos de análise e modelagem também ficam organizados na pasta `notebook/`.

Durante a etapa de modelagem, foram considerados diferentes algoritmos de classificação, permitindo comparar seus resultados e avaliar o desempenho de cada abordagem.

Os modelos desenvolvidos incluem:

- Árvore de Decisão;
- KNN;
- Naive Bayes;
- Regressão Logística;
- SVM.

Os resultados da avaliação são organizados no arquivo `metricas_modelos.json`, enquanto os modelos treinados são armazenados no formato `.joblib`.

O arquivo `modelo_credito.joblib` é utilizado para disponibilizar o modelo à aplicação.

## API REST

A API foi desenvolvida com Flask e organiza suas funcionalidades em rotas específicas.

Entre os recursos previstos na organização do backend estão:

- Verificação de funcionamento da API;
- Autenticação de usuários;
- Cadastro e gerenciamento de solicitantes;
- Análise preditiva de risco de crédito.

Os endpoints são organizados nos módulos da pasta `app/routes/`.

## Como executar o backend

### 1. Acessar a pasta do backend

No terminal do VS Code, entre na pasta:

```powershell
cd backend
```

### 2. Criar o ambiente virtual

Caso ainda não exista um ambiente virtual:

```powershell
python -m venv venv
```

### 3. Ativar o ambiente virtual

No Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```powershell
pip install -r requirements.txt
```

### 5. Iniciar a aplicação

Com o ambiente virtual ativado, execute:

```powershell
flask --app app.main run --debug --host 127.0.0.1 --port 5000
```

Após a inicialização, a API ficará disponível em:

`http://127.0.0.1:5000`

## Organização geral do projeto

O SmartCredit está organizado em pastas independentes na raiz do repositório, cada uma com uma responsabilidade específica:

- **backend/:** API, serviços, autenticação e integração com Machine Learning.
- **dataset/:** conjuntos de dados utilizados no projeto.
- **frontend/:** arquivos responsáveis pela interface da aplicação.
- **notebook/:** arquivos de análise, experimentação e modelagem.

Essa organização permite manter separadas as etapas de desenvolvimento do backend, preparação dos dados, construção da interface e experimentação dos modelos.

## Observações sobre o projeto

O SmartCredit é um MVP acadêmico e demonstrativo, desenvolvido como parte dos estudos da Pós-Graduação em Engenharia de Software.

Os dados utilizados na aplicação são fictícios. O dataset utilizado na etapa experimental de Machine Learning tem finalidade de estudo e avaliação dos algoritmos.

A classificação produzida pelo modelo deve ser interpretada como uma estimativa de risco, servindo como apoio à análise humana, e não como uma decisão automática de concessão ou recusa de crédito.

Também é importante considerar a avaliação de possíveis vieses nos dados e nos resultados dos modelos, além dos cuidados relacionados à privacidade e à proteção de dados pessoais, conforme a LGPD.

---

**SmartCredit — Análise Inteligente de Crédito**

Projeto acadêmico de desenvolvimento Full Stack com Python, Flask e Machine Learning.
