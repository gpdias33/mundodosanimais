# Mundo dos Animais

Blog de cuidado e bem-estar animal. Aplicação Django única e modular, com páginas
renderizadas no servidor.

Documentos de origem e PRD: `contexto/` e `PRD_Mundo_dos_Animais.md`.
Design System e logomarca: `design_system/` — fonte oficial de cores, tipografia e
espaçamentos (seção 9 do PRD).

## Stack

| Camada | Versão |
|---|---|
| Linguagem | Python 3.13 |
| Framework | Django 5.2 LTS |
| Banco | SQLite (padrão do Django) |
| Interface | Templates Django + Bootstrap 5.3 |
| Execução | Ambiente virtual do Python e `manage.py runserver` |

PostgreSQL, Docker e publicação em VPS só entram na etapa E6, depois da aplicação
pronta e homologada no computador (decisão D-20 do PRD). Até lá, nenhum arquivo de
Docker é criado e o projeto roda direto na máquina.

## Subir o projeto

Pré-requisito: **Python 3.13**. Nada mais precisa ser instalado — nem banco, nem Docker.

### Windows (PowerShell, na pasta do projeto)

```powershell
py -3.13 -m venv venv
venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements_dev.txt

copy .env.example .env

python manage.py migrate
python manage.py createcachetable
python manage.py create_groups
python manage.py createsuperuser
python manage.py runserver
```

### Linux e macOS

```bash
python3.13 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements_dev.txt

cp .env.example .env

python manage.py migrate
python manage.py createcachetable
python manage.py create_groups
python manage.py createsuperuser
python manage.py runserver
```

Acesse <http://localhost:8000> e entre no painel em <http://localhost:8000/painel/>.

Não pule o `copy .env.example .env`: sem o `.env`, qualquer comando do `manage.py`
para com a instrução de criá-lo. O `.env.example` já vem com `DEBUG=True`, que é o
suficiente para rodar no seu computador: o banco é um arquivo `db.sqlite3` criado pelo `migrate` e os e-mails
aparecem no terminal, sem servidor de e-mail. Nenhum segredo fica no código (RNF-010).

O `createsuperuser` pede e-mail, nome e senha — não há nome de usuário, porque a
entrada é pelo e-mail. A senha precisa de pelo menos 10 caracteres.

### Dar um perfil a uma conta

O superusuário já acessa tudo. Para as demais contas, entre em
<http://localhost:8000/django-admin/authentication/user/>, abra a conta e:

1. Marque **acessa o Django Admin** se a pessoa for administradora.
2. Em **Grupos**, escolha `Redator`, `Editor` ou `Administrador`.

O menu do painel passa a mostrar só o que aquele perfil pode acessar (RF-039).

## Comandos do dia a dia

```bash
python manage.py test                 # suíte completa
python manage.py test authentication  # um app
python manage.py create_groups        # recria/atualiza os grupos (idempotente)
python manage.py create_groups --dry-run
python manage.py collectstatic        # necessário só fora do ambiente local
flake8                                # estilo de código
coverage run manage.py test && coverage report
```

Para começar do zero, apague `db.sqlite3` e rode `migrate`, `createcachetable`,
`create_groups` e `createsuperuser` de novo.

## Endereços

| Página | URL |
|---|---|
| Início do blog | `/` |
| Painel | `/painel/` |
| Entrar | `/painel/entrar/` |
| Alterar senha | `/painel/alterar-senha/` |
| Recuperar senha | `/painel/senha/` |
| Usuários e grupos | `/django-admin/` |

Com `DEBUG=True`, o e-mail de recuperação de senha é impresso no terminal do
`runserver`; o link para criar a nova senha está dentro dele.

## Perfis

Criados por `python manage.py create_groups`, conforme a seção 3 do PRD:

| Grupo | No MVP |
|---|---|
| `Redator` | Cria e edita os próprios artigos; envia para revisão |
| `Editor` | Revisa, agenda, publica e organiza o conteúdo de todos |
| `Administrador` | Acessa tudo: usuários, permissões e configurações |

As permissões de artigos, categorias, tags, autores e imagens só existem depois que
os apps correspondentes entram (E1 em diante). O comando mostra o que ficou pendente
e pode ser executado de novo a cada etapa.

## Estrutura

```text
app/              projeto Django: configuração, rotas, views, métricas, templates e estáticos
authentication/   usuário próprio, acesso e grupos
docs/adr/         decisões técnicas registradas
contexto/         PRD e documentos de origem
design_system/    Design System e logomarca
```

Cada assunto do domínio vira um app próprio na raiz, a partir da E1 (seção 10 do PRD).

## Configuração

Tudo é lido de variáveis de ambiente, com valores padrão para o ambiente local.
A lista completa, comentada, está em `.env.example`. As principais:

| Variável | Padrão | Para que serve |
|---|---|---|
| `DEBUG` | `False` | Ligue só no seu computador |
| `SECRET_KEY` | — | Obrigatória quando `DEBUG=False` |
| `DB_ENGINE` | `sqlite` | `postgresql` só a partir da E6 |
| `SQLITE_PATH` | `db.sqlite3` | Onde fica o arquivo do banco |
| `LOGIN_ATTEMPT_LIMIT` | `5` | Tentativas antes do bloqueio temporário (RNF-007) |

## Etapas

A E0 (fundação) está concluída: repositório, ambiente virtual, SQLite, configuração
por variáveis de ambiente, usuário próprio, grupos, layout base e testes automáticos.
O plano completo está na seção 12 do PRD.
