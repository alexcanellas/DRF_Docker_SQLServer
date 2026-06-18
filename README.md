# Projeto Django REST + Docker + SQL Server
> Stack: Python 3.13 · Django 6 · Django REST Framework · mssql-django · Docker · SQL Server 2019 · Pytest para as API's, Model e Serializers.
> A idéia é que o projeto tenha uma Stack que contemple as tecnologias aciama.

## Conceitos importantes

### venv vs Docker
- *venv* isola dependências Python dentro do mesmo SO — leve, rápido, usado para o editor funcionar (IntelliSense, linting)
- *Docker* isola tudo (SO, runtime, libs, serviços) — replica o ambiente de produção localmente
- **Na prática:** use os dois juntos — venv no host para o VS Code, Docker para rodar e testar

### Variáveis de ambiente
- Credenciais **nunca** ficam hardcoded no código
- Ficam no arquivo `.env` na raiz do projeto
- `.env` **nunca** vai para o repositório — fica no `.gitignore`
- A biblioteca `python-decouple` lê o `.env` automaticamente

### Hierarquia de leitura do python-decouple
```
1º variável de ambiente do sistema (injetada pelo docker-compose)
        ↓ se não encontrar
2º arquivo .env
        ↓ se não encontrar
3º valor default do config()
```

### migrations
- `makemigrations` → cria o arquivo Python com as instruções do que fazer no banco ("receita")
- `migrate` → executa as instruções no banco configurado (cria as tabelas de verdade)
- Os arquivos de migration ficam versionados no repositório — qualquer dev que clonar e rodar `migrate` terá o banco idêntico

---

## 1. Estrutura do projeto

```
ProjetoNaUnha/
├── .venv/                  ← ambiente virtual (não vai pro repositório)
├── core/                   ← configuração do projeto (settings, urls principais)
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── funcionarios/           ← app de negócio
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
├── tests/                  ← testes automatizados
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_model.py
│   └── test_serializer.py
├── .dockerignore
├── .env                    ← credenciais (não vai pro repositório)
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── entrypoint.sh
├── manage.py
├── pytest.ini
├── requirements.txt
└── wait_for_db.py
```

### MÃO NA MASSA ###

## 2. Criar o ambiente local (venv)

```powershell
# Criar o venv
python -m venv .venv

# Ativar o venv (PowerShell)
.venv\Scripts\Activate.ps1

# Instalar dependências
pip install django djangorestframework mssql-django python-decouple

# Gerar o arquivo com as dependências
pip freeze > requirements.txt
```

## 3. Criar o projeto Django

```powershell
# Cria a estrutura base do projeto. O ponto (.) evita criar uma pasta extra — importante para o Docker
django-admin startproject core .

# Cria o app de funcionários
python manage.py startapp funcionarios
```

## 4. Configurar o settings.py

### Imports no topo
```python
from pathlib import Path
from decouple import config
```

### INSTALLED_APPS
```python
INSTALLED_APPS = [
    ...
    'rest_framework',   # Django REST Framework
    'funcionarios',     # nosso app
]
```

### SECRET_KEY, DEBUG, ALLOWED_HOSTS
```python
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost').split(',')
```

### DATABASES
```python
DATABASES = {
    'default': {
        'ENGINE': 'mssql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='1433'),
        'OPTIONS': {
            'driver': 'ODBC Driver 17 for SQL Server',
        },
    }
}
```

## 5. Criar o Model

`funcionarios/models.py`
```python
from django.db import models

class Funcionario(models.Model):
    nome = models.CharField(max_length=100)
    cargo = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    data_admissao = models.DateField()
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'funcionarios'
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} — {self.cargo}'
```

## 6. Criar o Serializer

O serializer faz a ponte entre o modelo Python e o JSON da API.

`funcionarios/serializers.py`
```python
from rest_framework import serializers
from .models import Funcionario

class FuncionarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Funcionario
        fields = '__all__'
        read_only_fields = ['id', 'criado_em']
```

## 7. Criar a View

O `ModelViewSet` implementa automaticamente as 5 operações do CRUD.

`funcionarios/views.py`
```python
from rest_framework import viewsets
from .models import Funcionario
from .serializers import FuncionarioSerializer

class FuncionarioViewSet(viewsets.ModelViewSet):
    queryset = Funcionario.objects.all()
    serializer_class = FuncionarioSerializer
```
| GET | list | Lista todos |
| POST | create | Cria novo |
| GET /id | retrieve | Busca por ID |
| PUT /id | update | Atualiza tudo |
| PATCH /id | partial_update | Atualiza parcial |
| DELETE /id | destroy | Remove |

## 8. Configurar as URLs

`funcionarios/urls.py`
```python
from rest_framework.routers import DefaultRouter
from .views import FuncionarioViewSet

router = DefaultRouter()
router.register(r'funcionarios', FuncionarioViewSet)
urlpatterns = router.urls
```

`core/urls.py`
```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('funcionarios.urls')),
]
```

> Cada app gerencia suas próprias rotas. O `core/urls.py` funciona como um hub que delega para cada app.

## 9. Criar o arquivo .env

`.env` (nunca vai pro repositório)
```bash
# Banco de dados
DB_NAME=funcionarios_db
DB_USER=sa
DB_PASSWORD=SuaSenha@123
DB_HOST=localhost
DB_PORT=1433

# Django
SECRET_KEY=django-insecure-troque-essa-chave-em-producao
DEBUG=True
ALLOWED_HOSTS=*
```

## 10. Criar o .gitignore

`.gitignore`
```
.venv
.env
__pycache__
*.pyc
*.pyo
db.sqlite3
```

## 11. Montar o Docker

### Dockerfile
```dockerfile
FROM python:3.13-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y wget gnupg2 apt-transport-https ca-certificates \
        libgssapi-krb5-2 libkrb5-3 \
    && mkdir -p /usr/share/keyrings \
    && wget -qO- https://packages.microsoft.com/keys/microsoft.asc \
        | gpg --dearmor > /usr/share/keyrings/microsoft-prod.gpg \
    && wget -qO /etc/apt/sources.list.d/mssql-release.list \
        https://packages.microsoft.com/config/debian/12/prod.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17 unixodbc-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x /app/entrypoint.sh

EXPOSE 8000
```

### .dockerignore
```
.venv
__pycache__
*.pyc
*.pyo
.env
db.sqlite3
```

### docker-compose.yml
```yaml
services:

  db:
    image: mcr.microsoft.com/mssql/server:2019-latest
    container_name: funcionarios_db
    environment:
      SA_PASSWORD: "${DB_PASSWORD}"
      ACCEPT_EULA: "Y"
      MSSQL_PID: "Express"
    ports:
      - "1434:1433"     # 1434 no host pois 1433 pode estar ocupado pelo SQL Server local
    volumes:
      - sqlserver_data:/var/opt/mssql

  web:
    build: .
    container_name: funcionarios_web
    entrypoint: ["bash", "/app/entrypoint.sh"]
    volumes:
      - .:/app          # espelho: edita no Windows, executa no container
    ports:
      - "8000:8000"
    depends_on:
      - db
    env_file:
      - .env
    environment:
      - DB_HOST=db      # dentro do Docker, containers se comunicam pelo nome do serviço
      - DB_PORT=1433    # porta interna do container (não a mapeada pro host)

volumes:
  sqlserver_data:       # volume persistente — dados sobrevivem ao container
```

> **Atenção:** `docker compose down` preserva o volume. `docker compose down -v` apaga o volume e os dados.

### wait_for_db.py - não monta o django enquanto o BD não sobe
```python
import pyodbc
import os
import sys

try:
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=' + os.environ['DB_HOST'] + ',' + os.environ['DB_PORT'] + ';'
        'UID=' + os.environ['DB_USER'] + ';'
        'PWD=' + os.environ['DB_PASSWORD'] + ';'
        'TrustServerCertificate=yes;'
    )
    conn.close()
    sys.exit(0)
except Exception as e:
    print(f'Erro: {e}', file=sys.stderr)
    sys.exit(1)
```

### entrypoint.sh
```bash
#!/bin/bash

echo "Aguardando o SQL Server inicializar..."

until python /app/wait_for_db.py 2>/dev/null
do
    echo "SQL Server ainda não está pronto — aguardando 2 segundos..."
    sleep 2
done

echo "SQL Server pronto!"

echo "Criando banco de dados se necessário..."
python -c "
import pyodbc, os
conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};SERVER=' + os.environ['DB_HOST'] + ',' + os.environ['DB_PORT'] + ';UID=' + os.environ['DB_USER'] + ';PWD=' + os.environ['DB_PASSWORD'] + ';TrustServerCertificate=yes;'
)
conn.autocommit = True
cursor = conn.cursor()
cursor.execute(\"IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = '\" + os.environ['DB_NAME'] + \"') CREATE DATABASE [\" + os.environ['DB_NAME'] + \"]\")
conn.close()
print('Banco de dados verificado!')
"

echo "Rodando migrations..."
python manage.py migrate

echo "Subindo o servidor Django..."
python manage.py runserver 0.0.0.0:8000
```

## 12. Testes com pytest

### Conceito

Os testes são organizados em três níveis:

| Nível | Arquivo | O que testa |
|---|---|---|
| API | `tests/test_api.py` | Endpoint completo — requisição HTTP → resposta |
| Model | `tests/test_model.py` | Regras do banco — campos, constraints, ordenação |
| Serializer | `tests/test_serializer.py` | Validação dos dados — entrada e saída JSON |

### Isolamento dos testes

O `@pytest.mark.django_db` isola cada teste via **transação**:
```
teste começa → abre uma transaction
    └── cria dados, faz requisições
teste termina → faz ROLLBACK
    └── banco volta ao estado original
```
Os dados nunca persistem entre testes — é isolamento por transação, não por banco.

### Instalar dependências

```powershell
pip install pytest pytest-django
pip freeze > requirements.txt
```

### Configurar o pytest

`pytest.ini` (na raiz do projeto)
```ini
[pytest]
DJANGO_SETTINGS_MODULE = core.settings
python_files = tests/*.py
python_classes = Test*
python_functions = test_*
```

Criar a pasta `tests/` com `__init__.py` vazio.

### Comandos

```powershell
# Rodar todos os testes
pytest tests/ -v

# Rodar só um arquivo
pytest tests/test_api.py -v

# Rodar só um teste específico
pytest tests/test_api.py::TestFuncionarioAPI::test_criar_funcionario -v

# Rodar com print visível
pytest tests/test_api.py -v -s
```

### Conceitos importantes

**`assert`** — verifica se uma condição é verdadeira, senão o teste falha:
```python
assert response.status_code == 200   # passa se retornou 200
assert funcionario.ativo == True     # passa se ativo é True
```

**`pytest.raises`** — verifica que um erro é lançado (testa caminhos de erro):
```python
with pytest.raises(Exception):
    Funcionario.objects.create(**payload_duplicado)
# passa se lançou exceção — falha se não lançou
```

**`fixture`** — dados reutilizáveis entre testes:
```python
@pytest.fixture
def funcionario_payload():
    return {"nome": "João", "email": "joao@empresa.com", ...}
```

## 13. Criar as migrations e subir

```powershell
# Criar as migrations do app (gera o arquivo de instruções)
python manage.py makemigrations funcionarios

# Subir o Docker (primeira vez — faz o build)
docker compose up --build

# Subir o Docker (próximas vezes)
docker compose up

# Derrubar os containers (preserva o volume do banco)
docker compose down

# Derrubar e apagar o volume (banco zerado)
docker compose down -v
```

## 14. Testar a API

```
GET    http://localhost:8000/api/funcionarios/
POST   http://localhost:8000/api/funcionarios/
GET    http://localhost:8000/api/funcionarios/1/
PUT    http://localhost:8000/api/funcionarios/1/
PATCH  http://localhost:8000/api/funcionarios/1/
DELETE http://localhost:8000/api/funcionarios/1/
```

### Exemplo de POST
```json
{
    "nome": "João Silva",
    "cargo": "Analista",
    "email": "joao.silva@empresa.com",
    "data_admissao": "2024-01-15",
    "ativo": true
}
```

---

## 15. Conectar ao banco pelo SSMS

```
Server name:    127.0.0.1,1434
Authentication: SQL Server Authentication
Login:          sa
Password:       SuaSenha@123
Encrypt:        Optional
```

> Use `127.0.0.1` em vez de `localhost` — o Docker escuta IPv4 e o Windows pode resolver `localhost` como IPv6 primeiro.

---

## Fluxo completo de inicialização do Docker

```
docker compose up
        ↓
Sobe container db (SQL Server)
Sobe container web (Django)
        ↓
web executa entrypoint.sh
        ↓
entrypoint chama wait_for_db.py em loop
    ├── falhou → aguarda 2s e tenta de novo
    └── conectou → continua
        ↓
Cria o banco se não existir
        ↓
Roda as migrations
        ↓
Sobe o Django na porta 8000
```
