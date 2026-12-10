# Controle Financeiro Pessoal

Aplicação de controle financeiro com interface Nuxt, API Django e persistência em SQLite.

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
