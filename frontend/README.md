# SmartCredit — Frontend

Bem-vindo ao frontend do **SmartCredit**! 

Aqui fica toda a parte visual do sistema, ou seja, as telas com as quais o usuário vai interagir.

Desenvolvemos a interface utilizando **HTML5, CSS3 e JavaScript**, com o objetivo de oferecer uma experiência simples e organizada para realizar login, cadastrar solicitantes fictícios, executar análises de risco de crédito e consultar os resultados.

O frontend se comunica com o backend do SmartCredit, desenvolvido em **Python e Flask**, enviando informações e recebendo as respostas da API.

> **Sobre os dados e a LGPD:** O SmartCredit é um projeto acadêmico e demonstrativo. Todos os dados utilizados nas telas são fictícios. Os resultados das análises servem apenas como apoio, não como decisão definitiva de crédito. É importante considerar possíveis vieses algorítmicos e manter a revisão humana.

---

##  1. Como funciona o frontend?

A interface foi desenvolvida de forma simples, sem precisar de frameworks ou processos complexos de compilação.

Cada tecnologia tem sua função:

- **HTML5:** organiza o conteúdo das páginas, como formulários, botões, tabelas e áreas de resultados.
- **CSS3:** cuida da aparência do sistema, incluindo cores, fontes, espaçamentos, layouts e adaptação para diferentes tamanhos de tela.
- **JavaScript:** adiciona as funcionalidades, captura as ações do usuário, envia informações para a API e atualiza as telas com os resultados recebidos.

Essa separação deixa o projeto mais organizado e facilita a manutenção de cada parte.

###  Como o frontend conversa com o backend?

Quando o usuário realiza uma ação, como entrar no sistema ou solicitar uma análise de crédito, o JavaScript envia uma requisição para a API Flask utilizando o `fetch`.

O backend processa a solicitação e devolve uma resposta em JSON. Depois, o frontend utiliza essas informações para atualizar a tela sem precisar recarregar a página inteira.

A comunicação acontece entre dois endereços locais:

- **Frontend:** `http://127.0.0.1:5500`
- **Backend:** `http://127.0.0.1:5000`

Como cada aplicação utiliza uma porta diferente, configuramos o CORS no backend para permitir essa comunicação durante o desenvolvimento.

###  E a sessão do usuário?

O navegador pode utilizar o `localStorage` ou o `sessionStorage` para guardar informações necessárias ao funcionamento da interface, como o token de autenticação e a identificação do operador fictício.

Essas informações ajudam a controlar o acesso às páginas internas e manter a experiência de navegação.

O armazenamento no navegador não substitui a validação de segurança do backend: as rotas protegidas precisam verificar a autenticação no servidor.

---

##  2. Como o frontend está organizado?

Para deixar tudo fácil de encontrar e manter, dividimos o frontend em três pastas principais: `html`, `css` e `javascript`.

Veja como ficou:

```text
SmartCredit/
└── frontend/
    ├── css/                         
    │   └── style.css                
    │
    ├── html/                        
    │   ├── login.html               
    │   ├── index.html               
    │   ├── solicitantes.html        
    │   └── analise.html             
    │
    ├── javascript/                  
    │   ├── config.js                
    │   ├── login.js                 
    │   ├── index.js                 
    │   ├── solicitantes.js          
    │   └── analise.js               
    │
    └── README.md
```

##  3. O que cada arquivo faz?

Vamos conhecer as principais páginas e os scripts que dão vida à interface.

### 1. Estilos — `css/style.css`

É aqui que definimos a identidade visual do SmartCredit!

Esse arquivo reúne os estilos utilizados nas páginas, como:

- Cores e tipografia.
- Organização dos menus e painéis.
- Aparência dos formulários e botões.
- Tabelas e informações dos solicitantes.
- Alertas e mensagens de retorno.
- Destaques visuais para os resultados das análises.
- Ajustes para diferentes tamanhos de tela.

Assim, conseguimos manter uma aparência consistente em todo o sistema.

### 2. Páginas — `html/`

Aqui ficam as telas que o usuário acessa durante a utilização do SmartCredit.

Cada página tem uma finalidade:

- **`login.html`:** tela de entrada para autenticação do operador.
- **`index.html`:** painel principal, com visão geral e acesso aos módulos.
- **`solicitantes.html`:** área para cadastrar, consultar e gerenciar solicitantes fictícios.
- **`analise.html`:** formulário para enviar informações, executar a análise de crédito e consultar o histórico de resultados.

### 3. Scripts — `javascript/`

É nessa pasta que ficam os códigos responsáveis pelo comportamento das páginas e pela comunicação com o backend.

Cada arquivo cuida de uma funcionalidade:

- **`config.js`:** centraliza o endereço da API (`http://127.0.0.1:5000`) e os recursos compartilhados pelos outros scripts.
- **`login.js`:** envia os dados de acesso ao backend e gerencia a sessão do usuário.
- **`index.js`:** verifica a sessão, consulta o status da API e atualiza as informações do painel.
- **`solicitantes.js`:** realiza o cadastro e a listagem de solicitantes por meio das requisições `POST` e `GET`.
- **`analise.js`:** envia os dados para a análise de risco e consulta o histórico de avaliações.

---

## 🚀 4. Como executar o frontend?

Para visualizar o SmartCredit no navegador, utilizamos a extensão **Live Server** do Visual Studio Code.

1. Abra a pasta principal do projeto no VS Code.
2. Localize `frontend/html/login.html`.
3. Clique com o botão direito no arquivo.
4. Selecione **Open with Live Server**.

O frontend será aberto no navegador, normalmente em:

`http://127.0.0.1:5500/frontend/html/login.html`

Para que todas as funcionalidades funcionem corretamente, o backend Flask também precisa estar em execução na porta `5000`.

---

##  5. Qual é a proposta da interface?

A ideia do frontend é tornar o uso do SmartCredit simples e intuitivo.

O usuário poderá acessar o sistema, cadastrar solicitantes fictícios, preencher as informações necessárias para a análise e visualizar a classificação gerada pelo modelo de Machine Learning.

Tudo isso em uma interface que reúne as principais funcionalidades do projeto em um só lugar.

**O objetivo é conectar a tecnologia à experiência do usuário, tornando a análise de risco de crédito mais organizada e fácil de acompanhar.**

---

**SmartCredit — Uma interface simples para uma análise inteligente.**
 