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
| Banco | SQLite no computador, PostgreSQL 18 nos containers |
| Interface | Templates Django + Bootstrap 5.3 |
| Execução | `manage.py runserver` no dia a dia; Docker Compose com Gunicorn e Nginx para publicar |

O desenvolvimento acontece com SQLite e `runserver`, sem Docker (decisão D-20 do
PRD). A pilha em containers existe para publicar — e também pode ser usada no
computador, quando quiser conferir o ambiente completo.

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

## Subir a pilha completa (como em produção)

Precisa do Docker Desktop. Com o `.env` preenchido (inclusive `POSTGRES_PASSWORD`):

```powershell
docker compose up -d --build
```

Sobem três serviços — PostgreSQL, aplicação (Gunicorn) e proxy (Nginx) — e o site
fica em <http://localhost:8080>. A verificação de saúde responde em
<http://localhost:8080/saude/>.

```powershell
docker compose ps                  # situação dos serviços
docker compose logs -f web         # log da aplicação
docker compose exec web python manage.py test    # a suíte roda no PostgreSQL
docker compose down                # para tudo, mantendo os dados
```

O site está no ar em <https://mundodosanimais.blog>. O roteiro da publicação —
migração dos dados, HTTPS, backup, monitoramento e reversão — está em
[`docs/e6-roteiro.md`](docs/e6-roteiro.md), já com o que foi conferido no servidor, e
a lista do lançamento em [`docs/lancamento.md`](docs/lancamento.md).

## Comandos do dia a dia

```bash
python manage.py test                 # suíte completa
python manage.py test authentication  # um app
python manage.py create_groups        # recria/atualiza os grupos (idempotente)
python manage.py create_groups --dry-run
python manage.py purge_data           # expurgo por prazo: cliques e contatos (RN-027)
python manage.py purge_data --dry-run
python manage.py clean_media          # lista arquivos de mídia sem registro
python manage.py clean_media --apply  # e apaga
python manage.py check --deploy       # conferência de segurança
coverage run manage.py test && coverage report
python manage.py collectstatic        # necessário só fora do ambiente local
flake8                                # estilo de código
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
| Categoria | `/categorias/caes/` |
| Subcategoria | `/categorias/caes/racas/` |
| Tag | `/tags/filhotes/` |
| Artigo | `/artigos/como-escolher-a-racao/` |
| Autor | `/autores/ana-lima/` |
| Busca | `/busca/?q=termo` |
| Institucionais | `/sobre/`, `/privacidade/`, `/cookies/`, `/termos/`, `/anuncie/` |
| Contato | `/contato/` |
| Sitemap | `/sitemap.xml` (índice) e `/sitemap-artigos.xml`, `/sitemap-categorias.xml`… |
| Robots | `/robots.txt` |
| Artigos (painel) | `/painel/artigos/` |
| Destaques | `/painel/artigos/destaques/` |
| Imagens | `/painel/imagens/` |
| Categorias | `/painel/categorias/` |
| Tags | `/painel/tags/` |
| Autores | `/painel/autores/` |
| Páginas | `/painel/paginas/` |
| Mensagens de contato | `/painel/mensagens/` |
| Redirecionamentos | `/painel/redirecionamentos/` |
| Produtos | `/painel/produtos/` |
| Marketplaces | `/painel/marketplaces/` |
| Relatório de cliques | `/painel/relatorios/cliques/` |
| Configurações | `/painel/configuracoes/` |
| Usuários e grupos | `/django-admin/` |
| Verificação de saúde | `/saude/` |

A rota das páginas institucionais casa com qualquer endereço de um nível, então vem
por último: nenhuma página cadastrada cobre uma rota fixa do blog.

Com `DEBUG=True`, o e-mail de recuperação de senha é impresso no terminal do
`runserver`; o link para criar a nova senha está dentro dele.

## Perfis

Criados por `python manage.py create_groups`, conforme a seção 3 do PRD:

| Grupo | No MVP |
|---|---|
| `Redator` | Cria e edita os próprios artigos; envia para revisão |
| `Editor` | Revisa, agenda, publica e organiza o conteúdo de todos |
| `Administrador` | Acessa tudo: usuários, permissões e configurações |

Todas as permissões do MVP já existem; o comando continua sendo idempotente e pode
ser executado de novo a cada etapa. Produtos e marketplaces são do Administrador:
redatores e editores apenas consultam os produtos, para inserir a referência no
artigo.

Além das permissões padrão do Django, os artigos têm três próprias: `publish_article`
(aprovar, devolver, agendar, publicar e arquivar), `feature_article` (destaques) e
`preview_article` (pré-visualizar o que ainda não é público).

## Estrutura

```text
app/              projeto Django: configuração, rotas, views, métricas, templates e estáticos
nginx/            configuração do proxy (computador e produção)
scripts/          entrada do contêiner, backup e restauração
authentication/   usuário próprio, acesso e grupos
categories/       categorias e subcategorias, em até dois níveis
tags/             tags
authors/          autores dos artigos
images/           biblioteca de imagens
articles/         artigos, fontes, fluxo editorial, histórico e páginas públicas
marketplaces/     marketplaces de destino dos links de produtos
products/         produtos divulgados e a ligação com os artigos
pages/            páginas institucionais e configurações gerais do site
contacts/         formulário de contato e mensagens recebidas
analytics/        visualizações por artigo e dia, cliques em produtos e relatórios
services/         comunicação com serviços externos (aviso por e-mail)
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

## Segurança e privacidade

- **Cabeçalhos**: política de conteúdo (CSP) sem `unsafe-inline`, com `nonce` nos
  blocos próprios; `Permissions-Policy` negando câmera, microfone e localização;
  CSRF, nosniff, clickjacking e, em produção, HSTS e HTTPS obrigatório.
- **Entrada**: bloqueio temporário após 5 tentativas em 15 minutos, senha com os
  validadores do Django e permissão conferida no servidor em cada tela.
- **Conteúdo**: tudo o que vem do editor passa por saneamento com lista de permissões.
- **Dados pessoais**: o inventário, o prazo de cada dado e o canal do titular estão em
  [`docs/lgpd.md`](docs/lgpd.md). Nenhum IP é gravado, nem nos logs.
- **Homologação**: o resultado da revisão da E5, com o que foi corrigido e o que ficou
  pendente, está em [`docs/homologacao-e5.md`](docs/homologacao-e5.md). O roteiro de
  aceite, tela por tela, está em [`docs/aceite-mvp.md`](docs/aceite-mvp.md).

## Identidade visual

Tudo vem do `design_system/` (seção 9 do PRD): cores, tipografia, espaçamentos e
ilustrações. Nenhuma tela define valor fora de `app/static/css/tokens.css`.

- **Barra do topo** com a frase do site, o e-mail de contato e as redes cadastradas
  em Configurações; abaixo dela, o menu acompanha a rolagem.
- **Abertura da página inicial** com a ilustração do Design System, chamada para os
  artigos e para o contato.
- **Faixa de categorias** com as ilustrações de `app/static/images/categorias/`. O
  arquivo é procurado pelo slug da categoria (`caes.png`, `gatos.png`, `peixes.png`,
  `galinhas.png`, `hamsters.png`, `coelhos.png`); categoria sem ilustração mostra a
  patinha sobre a mesma superfície pastel. Para dar ilustração a uma categoria nova,
  basta salvar o PNG com o nome do slug.
- **Faixa de abertura** nas páginas internas, com trilha e título.
- **Marca**: sem logotipo em Configurações, o cabeçalho, o rodapé e o painel mostram o
  nome do site em texto. Suba um logotipo na biblioteca de imagens e escolha-o em
  `/painel/configuracoes/` para substituir.

## Portal público

| Página | O que traz |
|---|---|
| Início | Destaques, mais recentes, mais lidos e categorias. Um bloco sem conteúdo não aparece |
| Categoria | Artigos da categoria e das subcategorias, 12 por página |
| Tag e Autor | Artigos relacionados àquela tag ou assinatura |
| Artigo | Trilha, autor, datas, imagem com `srcset`, aviso de tema sensível, fontes, tags, compartilhamento e até 4 relacionados |
| Busca | `/busca/?q=`, sem diferenciar acentos; resultado no título vem antes do resultado só no corpo; a página é `noindex` |
| Institucionais | Páginas editáveis no painel, criadas de uma vez por um botão |
| Contato | Formulário com campo-armadilha e limite de 5 envios por hora; a mensagem fica no painel mesmo se o e-mail de aviso falhar |
| 404 e 410 | A 404 oferece busca e categorias; artigo arquivado responde 410, ou 301 quando há substituto |

O compartilhamento (WhatsApp, Facebook, X e copiar link) não usa script de terceiros.
As visualizações são contadas por artigo e por dia, sem gravar IP: repetições do mesmo
leitor em 30 minutos contam uma vez, e robôs e usuários internos não contam.

## Links de produtos

O blog não vende nada: os produtos levam ao marketplace, e a compra acontece lá.

- **Cadastro em um lugar só.** O marketplace guarda o modo de link e se pode exibir
  preço; o produto guarda nome, descrição, imagem, endereços, texto do botão e
  situação. O artigo nunca guarda o link de afiliado, só a referência ao produto:
  trocar o link no cadastro atualiza todos os artigos (RN-015).
- **No texto.** Escreva `[[produto:referencia]]` no conteúdo do artigo, no lugar onde
  o card deve aparecer. A referência pronta para copiar fica na lista de produtos.
  Produtos escolhidos no campo "Produtos no bloco final" aparecem depois do texto.
- **Fora do ar.** Desativar o produto, ou o marketplace, faz o card sumir de todos os
  artigos sem deixar espaço vazio nem link quebrado (RN-016).
- **Avisos.** O aviso de link comercial aparece antes do primeiro produto e em cada
  card; todo link sai com `rel="sponsored nofollow noopener"`.
- **Preço.** Opcional, e só aparece se o marketplace permitir e a última verificação
  tiver até 7 dias, sempre com a ressalva de que pode ter mudado (RN-019).
- **Cliques.** Com link direto, a página avisa o servidor em paralelo; com
  redirecionamento, o clique passa por `/ir/<referencia>/`. Nos dois casos o leitor
  chega ao marketplace mesmo se o registro falhar, e nada identifica quem clicou.
- **Relatório.** `/painel/relatorios/cliques/` filtra por produto, artigo e período e
  exporta CSV. Clique não é venda nem comissão: as vendas são conferidas na conta de
  cada marketplace (RN-020).

## SEO

- **Título e descrição** de cada página saem dos campos de SEO; quando estão vazios,
  vêm do título e do resumo do conteúdo, cortados em 70 e 160 caracteres sem partir
  palavra.
- **URL canônica** em toda página, absoluta. Cada página de uma listagem é canônica
  para si mesma; a busca é canônica para `/busca/` e fica fora do índice.
- **Open Graph e Twitter Card** com título, descrição, endereço e imagem de destaque.
- **Dados estruturados** em JSON-LD: `Organization` em todas as páginas, mais
  `BlogPosting` e `BreadcrumbList` no artigo e `Person` na página do autor.
- **Sitemap** montado a cada pedido, dividido por tipo de conteúdo. Só entra conteúdo
  público: rascunho, agendado para o futuro, arquivado e página não publicada ficam de
  fora. Artigo novo aparece assim que fica público.
- **Redirecionamentos**: mudar o endereço de um conteúdo já publicado cria sozinho o
  301 do endereço antigo para o novo. Os pares não formam cadeia, e um endereço
  reservado não pode ser usado por outro conteúdo. A lista fica em
  `/painel/redirecionamentos/`, onde também dá para criar pares à mão.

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
- **E2. Portal público** — início, listagens, artigo, busca, institucionais, contato,
  páginas de erro, configurações gerais e contagem de visualizações.
- **E3. SEO** — metadados automáticos, canônica, Open Graph, dados estruturados,
  sitemap, `robots.txt` e redirecionamentos 301.
- **E4. Links de produtos** — marketplaces, produtos, cards no artigo, avisos
  comerciais, registro de cliques, relatório com CSV e tela inicial do painel com
  dados reais.
- **E5. Homologação local** — revisão de segurança, acessibilidade, desempenho,
  privacidade e textos, com as correções e as pendências registradas em
  `docs/homologacao-e5.md`.
- **E6. Containers e publicação** — dados migrados para o PostgreSQL, pilha com um
  comando, backup e restauração testados e desempenho medido com 1.000 artigos. O
  site está **no ar** em <https://mundodosanimais.blog> desde 31/12/2026, com HTTPS,
  backup diário e renovação do certificado agendados. Seguem em aberto o e-mail de
  saída, a cópia dos backups para fora do servidor e o monitoramento externo — todos
  dependem de conta em terceiros e estão descritos em `docs/lancamento.md`.

O plano completo está na seção 12 do PRD.
