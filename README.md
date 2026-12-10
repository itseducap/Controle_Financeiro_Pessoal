# Controle Financeiro Pessoal

Aplicação de controle financeiro com interface Nuxt, API Django e persistência em SQLite.

## Como usar o Orbit

Siga as instruções para [executar localmente](#executar-localmente) e abra
[http://127.0.0.1:3000](http://127.0.0.1:3000). O exemplo abaixo acompanha
uma conta corrente, o salário do mês, uma compra e uma reserva de emergência.

### 1. Acesse sua conta

Se for o primeiro acesso e o banco estiver vazio, preencha o nome, o CPF,
o nome de usuário ou e-mail e uma senha com pelo menos 11 caracteres.
Telefone e data de nascimento são opcionais. Depois de criar a conta,
o Orbit abre a **Visão geral**. Nos acessos seguintes, entre com as
credenciais cadastradas.

### 2. Adicione uma conta financeira

1. No menu lateral, abra **Contas** e clique em **Adicionar conta**.
2. Escolha **Conta corrente**, dê um nome à conta e informe o saldo que
   você já tinha antes de registrar os lançamentos. Para acompanhar o
   exemplo, comece com **R$ 1.000,00**.
3. Clique em **Adicionar conta**. Use os filtros em **Contas** para
   consultar um tipo específico ou clique em **Editar** para alterar o
   nome e a descrição de uma conta existente.

Para cadastrar um **Cartão de crédito**, informe o limite de crédito.
Você também pode informar os dias de fechamento e vencimento. Na lista
de contas, o cartão mostra o limite disponível e o valor da fatura.

### 3. Registre receitas, despesas e transferências

Abra **Visão geral** ou **Lançamentos** e clique em **Adicionar lançamento**.
Preencha a descrição, o valor e a data. Depois, escolha o tipo e as contas
envolvidas e confirme em **Adicionar lançamento**.

| Tipo | Como usar |
| --- | --- |
| **Receita** | Para registrar um salário de **R$ 3.000,00**, selecione a conta corrente que recebeu o dinheiro. |
| **Despesa** | Para registrar **R$ 150,00** de compras, selecione **Alimentação e mercado** e a conta ou o cartão usado. Se escolher o cartão, a compra entra na fatura. |
| **Transferência** | Escolha duas contas diferentes. O valor sai da conta de origem e entra na conta de destino. |
| **Pagar fatura** | Escolha a conta de origem e o cartão a pagar. O valor sai da conta e reduz a fatura. Você pode pagar parte do valor em aberto. |

Use o seletor **Mês de referência** para consultar o mês correspondente
à data do lançamento. Na seção **Lançamentos**, use a busca para localizar
itens por descrição, categoria ou meta.

### 4. Defina o orçamento do mês

Selecione o **Mês de referência**, abra **Orçamentos** e clique em
**Gerenciar**. Informe um limite para cada categoria e clique em
**Salvar orçamento**. Por exemplo, com um limite de **R$ 500,00** para
**Alimentação e mercado**, a compra de **R$ 150,00** do exemplo aparece
como **30%** do limite, se foi registrada no mesmo mês.

### 5. Crie uma meta e faça o primeiro aporte

1. Abra **Metas** e clique em **+ Nova meta**.
2. Dê à meta o nome **Reserva de emergência**, informe um valor alvo de
   **R$ 2.000,00** e clique em **Criar meta**. O Orbit cria uma conta
   poupança vinculada à meta.
3. Adicione uma **Transferência** de **R$ 200,00** da conta corrente
   para essa poupança. No campo **Meta de economia**, selecione
   **Reserva de emergência** antes de salvar.
4. Volte a **Metas** para ver o progresso de **R$ 200,00 de R$ 2.000,00**.

### 6. Acompanhe o painel

Use **Visão geral** para consultar os totais do mês e **Relatórios** para
alternar o gráfico de fluxo de caixa entre **Semana**, **Mês** e **Ano**.
Em **Configurações**, você pode mudar o idioma entre português e inglês
ou clicar em **Sair** para encerrar a sessão.

## Arquitetura

O Orbit usa Nuxt, Vue e TypeScript para a interface. O Django autentica o usuário,
valida as operações, calcula os indicadores do painel e grava os dados no SQLite.
A interface consulta e altera os dados por meio da API JSON.

```text
Navegador (Nuxt/Vue) ── /api/ ──► Django ── ORM ──► SQLite
```

Em desenvolvimento, o Nuxt roda em `127.0.0.1:3000` e encaminha
`/api/` para o Django em `127.0.0.1:8000`. O Django identifica o usuário
pelo cookie de sessão e exige um token CSRF nas requisições de escrita.
A API recebe e devolve valores monetários em centavos inteiros. Os modelos
usam `Decimal` para os valores em reais.

### Frontend

| Módulo | Responsabilidade |
| --- | --- |
| [`app/pages/index.vue`](frontend/app/pages/index.vue) | Página principal. Organiza a navegação, seleciona o painel ativo e abre os formulários. |
| [`app/components/`](frontend/app/components/) | Painéis, gráficos, tabela de lançamentos, formulários e controles reutilizáveis, como seletores, calendário e modal. |
| [`useDashboard.ts`](frontend/app/composables/useDashboard.ts) | Mantém o estado do painel e da sessão, consulta os lançamentos por mês, gerencia a paginação e atualiza os dados após operações de escrita. |
| [`api.ts`](frontend/app/utils/api.ts) e [`finance.ts`](frontend/app/types/finance.ts) | Cliente HTTP com tratamento de erros e token CSRF, acompanhado dos tipos usados nas requisições e respostas. |
| [`useLanguage.ts`](frontend/app/composables/useLanguage.ts), [`translations.ts`](frontend/app/utils/translations.ts) e [`useFinanceFormat.ts`](frontend/app/composables/useFinanceFormat.ts) | Seleção de idioma, textos em português e inglês e formatação de valores para a interface. |
| [`main.css`](frontend/app/assets/css/main.css) e [`nuxt.config.ts`](frontend/nuxt.config.ts) | Estilos e variáveis de tema, configuração do Nuxt como aplicação executada no navegador e proxy de desenvolvimento. |

### Backend

| Módulo | Responsabilidade |
| --- | --- |
| [`backend/setup/`](backend/setup/) | Configuração do Django e roteamento principal, incluindo o prefixo `/api/`. |
| [`api_urls.py`](backend/app/api_urls.py) e [`api_views.py`](backend/app/api_views.py) | Rotas de autenticação, painel, contas, lançamentos, metas e orçamentos. As views validam as requisições, consultam ou acionam os modelos e montam as respostas JSON. |
| [`models.py`](backend/app/models.py) e [`migrations/`](backend/app/migrations/) | Expõem os modelos ao Django e registram a evolução da estrutura do banco e dos dados existentes. |
| [`classes/Pessoa.py`](backend/app/classes/Pessoa.py) e [`Usuario.py`](backend/app/classes/Usuario.py) | Dados de pessoas físicas e jurídicas. `Usuario` especializa `PessoaFisica` e concentra o cadastro e a criação do hash da senha. |
| [`classes/Conta.py`](backend/app/classes/Conta.py) | Conta base e tipos carteira, corrente, poupança, cartão de crédito, investimento e outro. `aplicar_movimento()` atualiza o saldo da conta ou delega a atualização da fatura ao cartão. |
| [`classes/Transacao.py`](backend/app/classes/Transacao.py) | Registro comum de lançamentos e regras para `Receita`, `Despesa` e `Transferencia`. Pagamento de fatura é uma modalidade de transferência. |
| [`Categoria.py`](backend/app/classes/Categoria.py) e [`Orcamento.py`](backend/app/classes/Orcamento.py) | Categorias dos lançamentos e limites de gastos por usuário, categoria e mês. |
| [`MetaFinanceira.py`](backend/app/classes/MetaFinanceira.py) e [`Parcelamento.py`](backend/app/classes/Parcelamento.py) | Metas com valor alvo, progresso e conta poupança vinculada. O modelo de parcelamento pode ser associado a uma transferência. |

`Conta` e `Transacao` são modelos concretos. O Django guarda os campos comuns
na tabela base e vincula os campos específicos à tabela do subtipo. Assim, o
painel consegue consultar todos os lançamentos pela tabela de `Transacao`.

### Diagrama de classes

O diagrama reúne os modelos e as classes de erro do Orbit. As setas com
triângulo indicam herança, as linhas contínuas mostram os vínculos entre modelos
e as setas tracejadas indicam dependências. As multiplicidades refletem os
campos do banco. `0..1` indica um vínculo opcional.

```mermaid
classDiagram
    direction TB

    class Pessoa {
        <<abstract>>
        +str nome
        +str email
        +str telefone
    }
    class PessoaFisica {
        +str cpf
        +date data_nascimento
    }
    class PessoaJuridica {
        +str cnpj
        +str razao_social
    }
    class Usuario {
        +str login
        +str senha_hash
        +datetime data_criacao
        +adicionarConta() Usuario
    }

    class Conta {
        +str nome
        +str descricao
        +Decimal saldo
        +bool ativa
        +bool padrao
        +aplicar_movimento(variacao)
        +alterar_saldo(variacao) bool
    }
    class Carteira
    class ContaCorrente {
        +Decimal limite
    }
    class Poupanca {
        +Decimal taxa_rendimento
    }
    class CartaoCredito {
        +Decimal limite
        +int dia_fechamento
        +int dia_vencimento
        +Decimal valor_fatura
        +Decimal limite_disponivel
        +aplicar_movimento(variacao)
        +atualizar_fatura(variacao) bool
    }
    class Investimento {
        +Decimal taxa_rendimento
    }
    class Outro

    class Transacao {
        +Decimal valor
        +date data
        +str descricao
        +bool efetivada
        +registrar_solicitacao(usuario, dados)
        +gerar_movimentos()
    }
    class Receita {
        +str fonte
        +bool recorrente
        +gerar_movimentos()
    }
    class Despesa {
        +str forma_pagamento
        +bool fixa
        +gerar_movimentos()
    }
    class Transferencia {
        +bool pagamento_fatura
        +gerar_movimentos()
    }

    class Categoria {
        +str nome
        +str tipo
        +resolver(nome, tipo) Categoria
    }
    class Orcamento {
        +int mes
        +int ano
        +Decimal valor_limite
    }
    class MetaFinanceira {
        +str nome
        +Decimal valor_alvo
        +Decimal valor_atual
        +date data_limite
        +criar_com_poupanca() MetaFinanceira
        +atualizar_valor_atual(variacao) bool
    }
    class Parcelamento {
        +int num_parcelas
        +Decimal valor_parcela
        +int parcela_atual
    }

    class MovimentoInvalido {
        <<exception>>
    }
    class TransacaoInvalida {
        <<exception>>
        +dict fields
        +str code
        +int status
    }
    class ApiError {
        <<frontend>>
        +number status
        +ApiFailure details
    }

    Pessoa <|-- PessoaFisica
    Pessoa <|-- PessoaJuridica
    PessoaFisica <|-- Usuario

    Conta <|-- Carteira
    Conta <|-- ContaCorrente
    Conta <|-- Poupanca
    Conta <|-- CartaoCredito
    Conta <|-- Investimento
    Conta <|-- Outro

    Transacao <|-- Receita
    Transacao <|-- Despesa
    Transacao <|-- Transferencia

    Conta "0..*" --> "0..1" Usuario : usuario
    Transacao "0..*" --> "0..1" Usuario : usuario
    Transacao "0..*" --> "0..1" Conta : conta
    Transacao "0..*" --> "0..1" Categoria : categoria
    Transacao "0..*" --> "0..1" Orcamento : orcamento
    Transacao "0..*" --> "0..1" MetaFinanceira : meta
    Transferencia "0..*" --> "1" Conta : conta_origem
    Transferencia "0..*" --> "1" Conta : conta_destino
    Transferencia "0..*" --> "0..1" Parcelamento : parcelamento
    Orcamento "0..*" --> "0..1" Usuario : usuario
    Orcamento "0..*" --> "0..1" Categoria : categoria
    MetaFinanceira "0..*" --> "0..1" Usuario : usuario
    MetaFinanceira "0..1" --> "1" Poupanca : conta

    Conta ..> MovimentoInvalido : lança
    Transacao ..> MovimentoInvalido : captura
    Transacao ..> TransacaoInvalida : lança
```

No frontend, o cliente HTTP usa `ApiError` para representar respostas de erro
da API. A ligação com o backend ocorre pelo JSON devolvido na resposta HTTP.

### Fluxograma de rotas e funcionalidades

A interface usa a rota `/` para exibir o painel e suas seções. O fluxograma
mostra quais rotas da API cada operação aciona.

```mermaid
flowchart TD
    inicio(["Abrir Orbit em /"]) --> consulta["GET /api/dashboard/"]
    consulta --> acesso{"Resposta da API"}
    acesso -->|"Primeiro usuário"| cadastro["Cadastro · POST /api/auth/register/"]
    acesso -->|"Sessão necessária"| login["Login · POST /api/auth/login/"]
    cadastro -->|"Sucesso"| consulta
    login -->|"Sucesso"| consulta
    acesso -->|"Sessão ativa"| painel["Painel do mês selecionado"]

    painel --> visao["Visão geral e relatórios"]
    visao --> indicadores["Consultar totais e gráfico de fluxo de caixa"]
    painel --> lancamentos["Lançamentos"]
    lancamentos --> listar["Buscar e paginar · GET /api/transactions/"]
    lancamentos --> registrar["Registrar receita, despesa, transferência ou pagamento de fatura"]
    registrar --> gravar["POST /api/transactions/"]
    painel --> contas["Contas"]
    contas --> criarConta["Criar · POST /api/accounts/"]
    contas --> editarConta["Editar · PUT /api/accounts/{id}/"]
    painel --> planejamento["Planejamento"]
    planejamento --> meta["Criar meta e poupança vinculada · POST /api/goals/"]
    planejamento --> orcamento["Atualizar limites · PUT /api/budgets/{mês}/"]
    painel --> idioma["Configurações · alterar idioma"]
    painel --> sair["Sair · POST /api/auth/logout/"]
    sair -->|"Sessão encerrada"| login
```

Ao trocar o mês ou o período do gráfico, a interface consulta o painel novamente.
Para enviar dados, o cliente obtém o token em `GET /api/auth/csrf/` quando necessário.

### Como um lançamento é registrado

1. O formulário envia o tipo, o valor, a data e as contas envolvidas para
   `POST /api/transactions/`. A API cria o objeto do subtipo correspondente.
2. `registrar_solicitacao()` valida o valor e seleciona as contas ativas do
   usuário. Quando há uma meta, a transferência deve ter como destino a
   poupança vinculada a essa meta.
3. O lançamento é salvo e `gerar_movimentos()` informa quais contas recebem
   cada crédito ou débito. Uma receita gera um crédito, uma despesa gera um
   débito e uma transferência gera um débito na origem e um crédito no destino.
4. As contas aplicam os movimentos e, quando a transferência está vinculada a
   uma meta, seu progresso é atualizado. A gravação é atômica. Se uma atualização
   falhar, o Django desfaz o lançamento e as alterações já aplicadas.

Para exibir o painel, o frontend consulta `GET /api/dashboard/`, que reúne
contas, metas, orçamentos, totais e dados do gráfico. A lista paginada e a busca
de lançamentos usam `GET /api/transactions/` com o mês selecionado.

## Executar localmente

No PowerShell, a partir da raiz do projeto:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Se o banco estiver vazio, o Orbit mostra o formulário para criar o primeiro usuário.
Se preferir, cadastre o primeiro usuário pelo shell do Django:

```powershell
.\.venv\Scripts\python.exe manage.py shell
```

```python
from getpass import getpass
from app.classes.Usuario import Usuario

Usuario.adicionarConta(
    nome="Orbit User",
    cpf="000.000.000-00",
    login="orbit",
    senha=getpass("Senha (mais de 10 caracteres): "),
)
```

Em outro terminal, inicie o frontend:

```powershell
cd frontend
npm ci
npm run dev
```

Abra **http://127.0.0.1:3000** e entre com o login e a senha cadastrados. O Nuxt encaminha as chamadas `/api/` para o Django. Contas, lançamentos, metas e orçamentos são salvos no banco SQLite na raiz do projeto.

## Build estático

Na pasta `frontend`, rode `npm run generate`. O build fica em `frontend/.output/public`.
A interface publicada precisa acessar o Django pelo caminho `/api/` na mesma
origem. O proxy configurado no Nuxt funciona durante o desenvolvimento.
