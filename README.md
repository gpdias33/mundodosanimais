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
| Artigos | `/painel/artigos/` |
| Destaques | `/painel/artigos/destaques/` |
| Imagens | `/painel/imagens/` |
| Categorias | `/painel/categorias/` |
| Tags | `/painel/tags/` |
| Autores | `/painel/autores/` |
| Usuários e grupos | `/django-admin/` |

As páginas públicas do blog (listagens, artigo, busca e institucionais) entram na E2.

Com `DEBUG=True`, o e-mail de recuperação de senha é impresso no terminal do
`runserver`; o link para criar a nova senha está dentro dele.

## Perfis

Criados por `python manage.py create_groups`, conforme a seção 3 do PRD:

| Grupo | No MVP |
|---|---|
| `Redator` | Cria e edita os próprios artigos; envia para revisão |
| `Editor` | Revisa, agenda, publica e organiza o conteúdo de todos |
| `Administrador` | Acessa tudo: usuários, permissões e configurações |

As permissões de artigos, categorias, tags, autores e imagens já existem. Falta só a
de produtos, que entra na E4: o comando lista o que ficou pendente e pode ser
executado de novo a cada etapa.

Além das permissões padrão do Django, os artigos têm três próprias: `publish_article`
(aprovar, devolver, agendar, publicar e arquivar), `feature_article` (destaques) e
`preview_article` (pré-visualizar o que ainda não é público).

## Estrutura

```text
app/              projeto Django: configuração, rotas, views, métricas, templates e estáticos
authentication/   usuário próprio, acesso e grupos
categories/       categorias e subcategorias, em até dois níveis
tags/             tags
authors/          autores dos artigos
images/           biblioteca de imagens
articles/         artigos, fontes, fluxo editorial e histórico
docs/adr/         decisões técnicas registradas
contexto/         PRD e documentos de origem
design_system/    Design System e logomarca
```

Cada assunto do domínio é um app próprio na raiz (seção 10 do PRD). Dentro de `app/`,
`text.py` cuida de slug e normalização para busca, `html.py` faz o saneamento do
conteúdo e `mixins.py` reúne as peças comuns das telas do painel.

## Fluxo editorial

As situações do artigo e as passagens entre elas seguem o diagrama da seção 6 do PRD:

```text
rascunho ──enviar──▶ em revisão ──devolver (com comentário)──▶ rascunho
rascunho ──editor agenda/publica──▶ agendado | publicado
em revisão ──aprovar──▶ agendado | publicado
agendado ──cancelar──▶ rascunho        agendado ──data alcançada──▶ público
publicado ──arquivar──▶ arquivado      arquivado ──reabrir──▶ rascunho
```

- O **redator** escreve, ilustra e envia para revisão os próprios artigos. Durante a
  revisão, o artigo fica bloqueado para ele; a URL de artigo de outra pessoa responde
  403.
- O **editor** devolve (com comentário obrigatório), aprova, agenda, publica, arquiva
  e organiza categorias, tags, autores e destaques.
- Para sair do rascunho são obrigatórios título, endereço, resumo, conteúdo,
  categoria, autor e imagem de destaque com texto alternativo. A tela do artigo lista
  o que falta.
- Artigo de **tema sensível** exige ao menos uma fonte e um revisor com nome e
  qualificação, e exibe o aviso de procurar um profissional habilitado.
- Agendamento é resolvido na consulta: um artigo marcado para as 8h fica público às
  8h de Brasília, sem `cron` e sem fila.
- Artigos não são excluídos pelo painel, apenas arquivados. Toda mudança de situação
  ou de endereço fica registrada com usuário, data e hora.

O conteúdo colado no editor é saneado por lista de permissões na gravação: subtítulos,
listas, citações, tabelas, links, imagens e vídeo do YouTube ou Vimeo passam; o resto,
incluindo `<script>`, é removido.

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

Concluídas:

- **E0. Fundação** — repositório, ambiente virtual, SQLite, configuração por variáveis
  de ambiente, usuário próprio, grupos, layout base e testes automáticos.
- **E1. Núcleo editorial** — categorias, tags, autores, biblioteca de imagens, artigos
  e fluxo de revisão, com as transições e permissões cobertas por testes.

A próxima é a E2 (portal público). O plano completo está na seção 12 do PRD.
