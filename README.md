# Controle_Financeiro_Pessoal
Um pequeno software feito para controlar as finanças pessoas de forma mais fácil.

## Executar localmente

No PowerShell, a partir da raiz do projeto, prepare o banco SQLite e crie um usuário:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser --username orbit
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Se ainda não houver um ambiente Python neste projeto, execute `py -m venv .venv` antes
dos comandos acima. O painel começa sem lançamentos, metas e limites de orçamento.

Em outro terminal, abra o frontend:

```powershell
cd frontend
npm ci
npm run dev
```

Abra **http://127.0.0.1:3000** e entre com o usuário e a senha que você criou.
O Nuxt encaminha as chamadas de `/api/` para o Django na porta 8000.
Para começar a registrar lançamentos, crie uma conta em **Settings → Add account**.
A primeira conta criada pelo usuário se torna a conta padrão.

## Servir o build estático

Rode `npm run generate` na pasta `frontend`. Depois, o Django serve a interface
gerada em `frontend/.output/public` em **http://127.0.0.1:8000** e responde pelas
rotas `/api/` no mesmo endereço. O processo do Nuxt é necessário para
desenvolvimento, mas pode ser encerrado ao usar o build estático.

Para produção, configure `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY` e
`DJANGO_ALLOWED_HOSTS` e sirva `backend.wsgi:application` com HTTPS.
Use `DJANGO_DB_PATH` se o SQLite precisar ficar em outro volume.

Consulte o [plano da API](DJANGO_API_PLAN.md) para as rotas e os formatos JSON.
