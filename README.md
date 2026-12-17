# SmartCredit — Análise de Risco de Crédito com Machine Learning

**Pós-Graduação em Engenharia de Software — PUC-Rio Digital**  
**Sprint:** Qualidade de Software, Segurança e Sistemas Inteligentes

> **Aviso Acadêmico e de Governança (LGPD):** O **SmartCredit** é um projeto acadêmico e demonstrativo de apoio à análise de risco de crédito. Seus resultados não substituem o julgamento humano e devem passar por revisão humana antes de qualquer decisão. O projeto considera princípios de governança e proteção de dados, como finalidade, necessidade, transparência e revisão de decisões automatizadas. Os dados utilizados nas simulações da aplicação são fictícios.

---

## 1. Visão Geral e Objetivo do Projeto

O **SmartCredit** é uma aplicação *full stack* desenvolvida para demonstrar a construção, a integração e a avaliação de um sistema de análise de risco de crédito utilizando técnicas de Machine Learning.

O projeto reúne:

- **Backend:** API REST desenvolvida em Python com Flask, organizada em módulos para autenticação, gestão de solicitantes, análise de crédito e serviços de Machine Learning.
- **Frontend:** interface web desenvolvida com HTML5, CSS3 e JavaScript, com telas de login, painel principal, cadastro de solicitantes e análise de crédito.
- **Banco de dados:** SQLite, acessado diretamente pelo módulo `sqlite3` da biblioteca padrão do Python.
- **Machine Learning:** modelos de classificação treinados com o dataset Statlog (German Credit Data), incluindo pipelines de pré-processamento e avaliação.
- **Testes automatizados:** testes com `pytest` para verificar a integridade do modelo, seus critérios mínimos de desempenho e sua integração com o serviço de predição.
- **Governança:** atenção aos riscos de viés histórico, à proteção de dados e à necessidade de revisão humana dos resultados.

A aplicação tem finalidade acadêmica e demonstrativa. A classificação produzida pelo modelo representa uma estimativa de risco, não uma decisão definitiva sobre a concessão de crédito.

## 2. Arquitetura e Estrutura do Repositório

O projeto está organizado da seguinte forma:

```text
SmartCredit/
├── .gitignore
├── README.md
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── database.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── analise.py
│   │   │   ├── auth.py
│   │   │   └── solicitantes.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── credit_service.py
│   │       └── model_service.py
│   │
│   ├── ml/
│   │   ├── modelos_teste/
│   │   │   ├── arvore_decisao_german.joblib
│   │   │   ├── knn_german.joblib
│   │   │   ├── naive_bayes_german.joblib
│   │   │   ├── regressao_logistica_german.joblib
│   │   │   └── svm_german.joblib
│   │   ├── metricas_modelos.json
│   │   ├── modelo_credito.joblib
│   │   └── treinar_modelos.py
│   │
│   ├── tests/
│   │   └── test_modelo.py
│   ├── README.md
│   └── requirements.txt
│
├── dataset/
│   ├── dados_credito.csv
│   └── german_credit_original.csv
│
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── html/
│   │   ├── analise.html
│   │   ├── index.html
│   │   ├── login.html
│   │   └── solicitantes.html
│   ├── javascript/
│   │   ├── analise.js
│   │   ├── config.js
│   │   ├── index.js
│   │   └── login.js
│   └── README.md
│
└── notebook/
    └── analise_modelagem_german_credit.py
```

## 3. Tecnologias, Recursos e Aplicações por Camada

### 3.1. Backend — Python e Flask

O backend é responsável pelo processamento das requisições, pela comunicação com o banco de dados, pelas regras de negócio e pela integração com os modelos de Machine Learning.

**Python:** linguagem utilizada na implementação da API, dos serviços, do acesso ao banco de dados e dos componentes de aprendizado de máquina.

**Flask:** framework responsável pela inicialização da aplicação web, pelo registro das rotas HTTP e pela comunicação entre o frontend e os serviços do backend.

**Estrutura da aplicação (`backend/app/`):**

- `main.py`: ponto de entrada da aplicação Flask.
- `core/database.py`: configuração do banco SQLite, criação das conexões e inicialização das tabelas.
- `routes/`: organização dos endpoints da API.
- `services/`: implementação dos serviços de negócio e integração com os modelos de Machine Learning.

**Rotas da API:**

- `auth.py`: autenticação demonstrativa.
- `solicitantes.py`: operações relacionadas ao cadastro e à consulta de solicitantes.
- `analise.py`: funcionalidades relacionadas à análise de risco de crédito.

**Banco de dados — SQLite:**

O projeto utiliza SQLite com acesso direto pelo módulo `sqlite3`, disponível na biblioteca padrão do Python. Não é necessário instalar um servidor de banco de dados separado.

O arquivo `backend/app/core/database.py` contém as funções responsáveis pela conexão e inicialização do banco.

As principais tabelas são:

- `usuarios`: armazenamento dos dados de autenticação.
- `solicitantes`: cadastro dos solicitantes e seus atributos.
- `analises_credito`: armazenamento dos resultados das análises realizadas.

O banco é localizado em `backend/database/smartcredit.db` e sua estrutura é inicializada pela função `init_db()`.

O arquivo do banco é gerado localmente e não precisa ser versionado no GitHub.

### 3.2. Machine Learning — Modelos e Datasets

O módulo de Machine Learning está organizado em `backend/ml/`.

O projeto trabalha com modelos de classificação supervisionada para estimar o risco de crédito.

**Dataset principal — Statlog (German Credit Data):**

O conjunto de dados original foi obtido no repositório da UCI Machine Learning Repository:

- Nome: Statlog (German Credit Data).
- Identificação: UCI ID 144.
- Quantidade: 1.000 registros.
- Atributos: 20 variáveis explicativas.
- Variável-alvo original: classificação em duas categorias, identificadas pelos valores 1 e 2.

No processamento adotado pelo projeto, a variável-alvo é convertida para:

- `0`: bom pagador.
- `1`: maior risco de crédito.

Arquivo utilizado: `dataset/german_credit_original.csv`.

Fonte: [UCI Machine Learning Repository — Statlog (German Credit Data)](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data).

**Dataset de apoio:**

O repositório também contém `dataset/dados_credito.csv`, uma base utilizada no contexto de desenvolvimento e experimentação do projeto.

**Modelos de classificação:**

Foram organizados cinco algoritmos para experimentação e comparação:

1. K-Nearest Neighbors (KNN).
2. Árvore de Decisão.
3. Naive Bayes.
4. Support Vector Machine (SVM).
5. Regressão Logística.

Os artefatos de teste estão armazenados em `backend/ml/modelos_teste/`.

O modelo principal utilizado pela aplicação está em:

`backend/ml/modelo_credito.joblib`

O serviço `model_service.py` é responsável pela integração do modelo com o backend e pela realização das predições.

O script `treinar_modelos.py` reúne os recursos de treinamento dos modelos.

### 3.3. Frontend — HTML, CSS e JavaScript

O frontend é a parte visual da aplicação e permite a interação com as funcionalidades disponibilizadas pelo backend.

A estrutura está dividida em três diretórios:

**HTML (`frontend/html/`):**

- `login.html`: tela de acesso.
- `index.html`: painel principal.
- `solicitantes.html`: interface de cadastro e consulta de solicitantes.
- `analise.html`: interface para realizar e visualizar análises de risco de crédito.

**CSS (`frontend/css/`):**

O arquivo `style.css` reúne os estilos visuais, a organização dos elementos, os formulários, os cartões e os componentes da interface.

**JavaScript (`frontend/javascript/`):**

- `config.js`: configurações de comunicação com a API.
- `login.js`: funcionalidades da tela de autenticação.
- `index.js`: funcionalidades do painel principal.
- `analise.js`: funcionalidades da tela de análise de crédito.

A comunicação entre frontend e backend é realizada por requisições HTTP, utilizando JavaScript e a API REST desenvolvida com Flask.

**Servidor HTTP estático:**

Para executar o frontend localmente, pode ser utilizado o servidor HTTP simples disponibilizado pelo Python, por meio do comando `python -m http.server`.

### 3.4. Notebook — Análise e Modelagem

O diretório `notebook/` contém o arquivo:

`analise_modelagem_german_credit.py`

Esse arquivo reúne o processo experimental de análise e modelagem do conjunto German Credit.

Entre os recursos trabalhados estão:

**Análise exploratória de dados (EDA):**

- Inspeção das dimensões e características do dataset.
- Verificação de valores ausentes.
- Análise da distribuição da variável-alvo.
- Estatísticas descritivas e visualizações.

**Pré-processamento:**

- Separação dos dados em conjuntos de treinamento e teste.
- Divisão estratificada, preservando a proporção das classes.
- Tratamento de valores ausentes.
- Padronização ou normalização de variáveis numéricas.
- Codificação de variáveis categóricas.
- Organização das transformações por meio de pipelines do scikit-learn.

**Treinamento e avaliação:**

O notebook contempla a experimentação com cinco algoritmos de classificação: KNN, Árvore de Decisão, Naive Bayes, SVM e Regressão Logística.

Também reúne recursos de validação cruzada, busca de hiperparâmetros e avaliação de desempenho.

Entre as métricas utilizadas estão:

- ROC-AUC.
- Acurácia.
- Precisão.
- Recall.
- F1-Score.

O processo experimental permite comparar os modelos e analisar seus resultados antes da utilização dos artefatos na aplicação.

**Observação:** o arquivo publicado no repositório está no formato `.py`. Não há uma versão `.ipynb` incluída na estrutura publicada.

### 3.5. Testes Automatizados e Qualidade de Software

O projeto possui uma estrutura de testes em:

`backend/tests/test_modelo.py`

Os testes utilizam `pytest` e verificam aspectos relacionados ao modelo de Machine Learning.

Atualmente, o arquivo contempla quatro testes:

1. **Existência e carregamento do modelo:** verifica se o arquivo `modelo_credito.joblib` existe, se contém o pipeline esperado e se registra os 20 atributos de entrada.
2. **Critérios mínimos de desempenho:** verifica se o modelo atende aos limites definidos pelo projeto para ROC-AUC, acurácia e Recall.
3. **Rejeição de modelo com desempenho insuficiente:** utiliza um `DummyClassifier` para verificar se um modelo sem capacidade preditiva adequada é reprovado pelos critérios estabelecidos.
4. **Integração com ModelService:** verifica o carregamento do modelo e a geração de uma estimativa de probabilidade de risco.

Os limites definidos no teste são critérios de aceitação estabelecidos para este projeto. Eles não representam padrões universais de desempenho para modelos de crédito.

### 3.6. Ferramentas de Desenvolvimento

As principais ferramentas utilizadas no desenvolvimento são:

- **Visual Studio Code (VS Code):** edição e organização dos arquivos do projeto.
- **Python e ambiente virtual (`.venv`):** execução da aplicação e isolamento das dependências.
- **PowerShell:** execução de comandos no ambiente Windows.
- **Git e GitHub:** controle de versão e publicação do código-fonte.
- **Bibliotecas de Machine Learning:** pandas, NumPy, scikit-learn, SciPy e joblib.
- **pytest:** execução dos testes automatizados.
- **Navegador Web:** visualização e interação com as páginas do frontend.

## 4. Considerações sobre Qualidade, Segurança e Governança

O SmartCredit foi desenvolvido com finalidade acadêmica, buscando demonstrar a integração entre desenvolvimento de software, banco de dados e aprendizado de máquina.

Alguns cuidados importantes considerados no projeto são:

- **Revisão humana:** os resultados do modelo devem ser avaliados por uma pessoa responsável, sem automatizar isoladamente decisões de concessão ou recusa de crédito.
- **Viés algorítmico:** o German Credit é uma base histórica e pode refletir padrões e desigualdades presentes no contexto em que foi produzido. Seus resultados não devem ser interpretados como representativos de todos os perfis de solicitantes.
- **Proteção de dados:** as simulações da aplicação utilizam dados fictícios. O tratamento de dados pessoais em uma aplicação real exigiria medidas apropriadas de segurança, transparência e conformidade com a LGPD.
- **Segurança de credenciais:** senhas devem ser armazenadas de forma protegida, e credenciais demonstrativas ou padrões de desenvolvimento devem ser substituídos antes de qualquer utilização fora do ambiente acadêmico.
- **Artefatos de Machine Learning:** arquivos serializados, como os `.joblib`, devem ser carregados somente quando provenientes de fontes confiáveis.

## 5. Objetivo Acadêmico

O SmartCredit tem como objetivo demonstrar, na prática, como conceitos de Engenharia de Software, qualidade, segurança e Sistemas Inteligentes podem ser aplicados em uma solução integrada.

O projeto reúne desenvolvimento de API, interface web, persistência de dados, treinamento e avaliação de modelos de classificação, testes automatizados e preocupações de governança.

Dessa forma, a aplicação funciona como um MVP acadêmico para explorar o uso de Machine Learning como ferramenta de apoio à análise de risco de crédito, mantendo a revisão humana como parte essencial do processo.