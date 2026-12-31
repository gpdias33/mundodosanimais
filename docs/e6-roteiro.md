# Roteiro da E6 — containers, migração e publicação

Três partes, na ordem do PRD (seção 12): migrar os dados para o PostgreSQL, subir a
pilha em containers e publicar na VPS. As partes 1 e 2 já foram executadas e
conferidas no computador em 31/12/2026; o resultado está no fim deste documento. A
parte 3 depende da sua VPS e do domínio.

> Windows: rode tudo no PowerShell. Onde aparecer `docker compose exec`, o Git Bash
> converte caminhos como `/app/...` e quebra o comando — use o PowerShell, ou
> `MSYS_NO_PATHCONV=1` antes do comando.

---

## Parte 1 — Do SQLite para o PostgreSQL

Feita uma única vez, para levar o conteúdo que já existe.

### 1.1 Copiar o que existe hoje

```powershell
copy db.sqlite3 backups\db.sqlite3.antes-da-e6
tar -czf backups\midia-antes-da-e6.tar.gz media
```

### 1.2 Exportar os dados

```powershell
$env:PYTHONUTF8=1    # sem isso, o Windows grava o arquivo em cp1252 e a carga falha
python manage.py dumpdata --natural-foreign --natural-primary `
  --exclude contenttypes --exclude auth.permission --exclude auth.group `
  --exclude sessions --exclude admin.logentry `
  --indent 2 --output backups\dados-sqlite.json
```

O que fica de fora é recriado pelo `migrate` e pelo `create_groups`: tipos de
conteúdo, permissões, grupos, sessões e o log do Django Admin.

### 1.3 Subir a pilha e carregar

```powershell
docker compose up -d --build
docker compose cp backups\dados-sqlite.json web:/app/dados-sqlite.json
docker compose cp media/. web:/app/media/
docker compose exec web python manage.py loaddata dados-sqlite.json
```

O `loaddata` recebe o **nome do arquivo**, não o caminho absoluto.

### 1.4 Conferir

```powershell
docker compose exec web python manage.py shell
```

```python
from articles.models import Article
from images.models import MediaImage
from authentication.models import User
Article.objects.count(), MediaImage.objects.count(), User.objects.count()
a = Article.objects.filter(title__icontains='ração').first()
a.title, a.publish_at.astimezone(), a.cover.file.name
```

Compare com as mesmas contagens no SQLite e confira: acentos, datas no fuso de
Brasília, imagens aparecendo e entrada no painel funcionando.

### 1.5 Busca

A busca usa texto normalizado gravado junto com o artigo, então funciona igual nos
dois bancos. A busca textual do PostgreSQL (`search_vector`) só vale a pena quando o
volume crescer; hoje o `icontains` responde em menos de 100 ms com mil artigos.

---

## Parte 2 — A pilha em containers

### 2.1 Arquivos

| Arquivo | Para quê |
|---|---|
| `Dockerfile` | Imagem da aplicação, em duas etapas, rodando como usuário sem privilégio |
| `docker-compose.yml` | Banco, aplicação e proxy no computador (HTTP, porta 8080) |
| `docker-compose.prod.yml` | Sobreposição de produção: HTTPS, sem porta do banco, reinício automático |
| `nginx/nginx.conf` | Compressão, limites e formato de log |
| `nginx/conf.d/local.conf` | Proxy no computador |
| `nginx/conf.d/producao.conf` | HTTPS, redirecionamento de `www` e cache dos arquivos |
| `scripts/entrypoint.sh` | Espera o banco, migra, cria cache e grupos, coleta estáticos |
| `scripts/backup.sh` | Backup diário do banco e da mídia |
| `scripts/restore.sh` | Restauração a partir de uma cópia |
| `cron` | Backup, expurgo e conferência da mídia |

### 2.2 Subir no computador

```powershell
docker compose up -d --build
```

Acesse <http://localhost:8080>. A verificação de saúde fica em
<http://localhost:8080/saude/> e responde `{"estado": "ok", ...}`.

### 2.3 Comandos do dia a dia

```powershell
docker compose ps                     # situação dos três serviços
docker compose logs -f web            # log da aplicação
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py test     # a suíte roda no PostgreSQL
docker compose down                   # para tudo, mantendo os dados
docker compose down -v                # para tudo e APAGA os dados
```

### 2.4 O que o Nginx faz

- Serve `/static/` e `/media/` direto do disco, sem passar pela aplicação.
- Comprime HTML, CSS, JS e XML (o HTML da página inicial cai de 41 KB para 6 KB).
- Limita o envio a 6 MB, um pouco acima do limite de 5 MB da aplicação.
- Repassa `X-Forwarded-Proto`, que o Django usa para saber que a origem é HTTPS.

---

## Parte 3 — Publicação na VPS

**Executada em 31/12/2026.** O site está no ar em <https://mundodosanimais.blog>. O
que segue é o roteiro como foi seguido, já com os valores reais; o resultado da
conferência está em "O que foi conferido na VPS", no fim do documento.

| | |
|---|---|
| Servidor | Hostinger KVM 2 (2 vCPU, 8 GB, 100 GB), Ubuntu 24.04 LTS |
| Endereço | `195.200.1.154` |
| Projeto | `/opt/mundodosanimais`, do usuário `blog` |

### 3.1 Preparar o servidor

```bash
# Como root, na VPS (Ubuntu 24.04 ou Debian 13)
apt update && apt upgrade -y
apt install -y docker.io docker-compose-plugin git ufw

ufw default deny incoming
ufw default allow outgoing
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable

# Usuário sem privilégio para o projeto
adduser --disabled-password --gecos "" blog
usermod -aG docker blog
```

Desligue o acesso por senha no SSH (`PasswordAuthentication no` em
`/etc/ssh/sshd_config`) e use chave.

### 3.2 Trazer o projeto

```bash
su - blog
git clone <endereço-do-repositório> /opt/mundodosanimais
cd /opt/mundodosanimais
cp .env.example .env
```

No `.env` da VPS, preencha:

```ini
DEBUG=False
SECRET_KEY=<gere uma nova, 50+ caracteres>
ALLOWED_HOSTS=mundodosanimais.blog,www.mundodosanimais.blog
CSRF_TRUSTED_ORIGINS=https://mundodosanimais.blog,https://www.mundodosanimais.blog
SITE_URL=https://mundodosanimais.blog

DB_ENGINE=postgresql
POSTGRES_DB=mundodosanimais
POSTGRES_USER=mundodosanimais
POSTGRES_PASSWORD=<senha longa e única>

EMAIL_HOST=<servidor de e-mail>
EMAIL_HOST_USER=<usuário>
EMAIL_HOST_PASSWORD=<senha>
DEFAULT_FROM_EMAIL=nao-responda@mundodosanimais.blog
CONTACT_EMAIL=contato@mundodosanimais.blog
```

Para gerar a chave:

```bash
docker run --rm python:3.13-slim python -c "import secrets; print(secrets.token_urlsafe(64))"
```

### 3.3 Apontar o domínio

No painel do seu provedor de DNS, crie:

| Tipo | Nome | Valor |
|---|---|---|
| A | `@` | IP da VPS |
| A | `www` | IP da VPS |

Espere a propagação (`dig mundodosanimais.blog +short` devolvendo o IP).

### 3.4 Certificado HTTPS

```bash
# Com o Nginx ainda parado, emite o certificado
docker run --rm -p 80:80 \
  -v /opt/mundodosanimais/nginx/certs:/etc/letsencrypt \
  certbot/certbot certonly --standalone \
  -d mundodosanimais.blog -d www.mundodosanimais.blog \
  --email contato@mundodosanimais.blog --agree-tos --no-eff-email

# Os arquivos que o Nginx espera
cd /opt/mundodosanimais/nginx/certs
cp live/mundodosanimais.blog/fullchain.pem .
cp live/mundodosanimais.blog/privkey.pem .
```

O e-mail do certbot recebe o aviso de vencimento, então use um endereço que você lê
de verdade — aqui foi o `gpdias33@gmail.com`, e não o `contato@` do domínio, que
ainda não existe.

Renovação: o certificado vale 90 dias e a tarefa já está no arquivo `cron` do
projeto, instalada no passo 3.7. Para conferir sem esperar o vencimento:

```bash
cd /opt/mundodosanimais
docker compose -f docker-compose.yml -f docker-compose.prod.yml stop nginx
docker run --rm -p 80:80 -v /opt/mundodosanimais/nginx/certs:/etc/letsencrypt \
  certbot/certbot renew --standalone --dry-run
docker compose -f docker-compose.yml -f docker-compose.prod.yml start nginx
```

> O certbot grava o que está em `live/` como root. Por isso a cópia dos arquivos
> renovados é feita pelo `--deploy-hook`, **dentro** do contêiner: o usuário `blog`
> não consegue ler esses arquivos no host.

### 3.5 Subir

```bash
cd /opt/mundodosanimais
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.yml -f docker-compose.prod.yml ps
curl -fsS https://mundodosanimais.blog/saude/
```

### 3.6 Levar o conteúdo

```bash
# Do computador, envie o arquivo exportado e a mídia
scp backups/dados-sqlite.json blog@SEU-IP:/opt/mundodosanimais/
scp backups/midia-antes-da-e6.tar.gz blog@SEU-IP:/opt/mundodosanimais/

# Na VPS
docker compose -f docker-compose.yml -f docker-compose.prod.yml cp dados-sqlite.json web:/app/
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec web python manage.py loaddata dados-sqlite.json
tar -xzf midia-antes-da-e6.tar.gz
docker compose -f docker-compose.yml -f docker-compose.prod.yml cp media/. web:/app/media/
```

O `loaddata` traz **as contas junto com o conteúdo**, com as senhas que elas tinham
no seu computador. Antes de anunciar o endereço, trate as três:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec web python manage.py shell
```

```python
from authentication.models import User
User.objects.filter(email__endswith='@exemplo.com').update(is_active=False)
u = User.objects.get(email='gpdias33@gmail.com'); u.set_password('<senha nova>'); u.save()
```

As contas de homologação ficam desativadas em vez de apagadas, para que o painel
continue mostrando quem criou cada artigo. Depois apague os arquivos da carga, que
não têm por que ficar no servidor:

```bash
rm -f dados-sqlite.json midia-antes-da-e6.tar.gz
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec --user root web rm -f /app/dados-sqlite.json
```

### 3.7 Tarefas automáticas

O `cron` precisa poder escrever nos arquivos de log, que ainda não existem. Crie-os
como root, com o `blog` de dono:

```bash
for f in backup purge midia certificado; do
  install -m 640 -o blog -g blog /dev/null /var/log/mundodosanimais-$f.log
done
timedatectl set-timezone America/Sao_Paulo    # os horários do arquivo são locais
```

Depois, como `blog`:

```bash
crontab /opt/mundodosanimais/cron
crontab -l
```

São quatro tarefas: backup diário, expurgo por prazo, conferência semanal da mídia e
renovação mensal do certificado. Rode o backup uma vez à mão para conferir, em vez de
esperar as 3h:

```bash
cd /opt/mundodosanimais
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec -T db /app/scripts/backup.sh
```

Configure também a **cópia para fora do servidor** (RNF-013): descomente a linha do
`rclone` no `cron` e configure o destino (`rclone config`). Backup que mora só no
servidor não protege contra a perda do servidor.

### 3.8 Monitoramento

- Cadastre <https://mundodosanimais.blog/saude/> em um serviço externo de verificação
  (UptimeRobot, BetterStack ou equivalente), com alerta por e-mail a cada 5 minutos.
  É o que atende o RNF-014.
- O contêiner da aplicação já tem verificação de saúde própria: o Docker reinicia o
  serviço quando ele para de responder.
- Os logs saem no `docker compose logs`. Para guardar histórico, configure o driver
  de log do Docker ou envie para um serviço externo.

---

## Reversão

Se algo der errado depois de publicar:

```bash
cd /opt/mundodosanimais
git log --oneline -5                 # ache o commit que estava no ar
git checkout <commit-anterior>
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

As migrações do Django não são desfeitas automaticamente. Se a versão nova tiver
migração que muda o banco, reverta pelo backup:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml stop web
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec db sh /app/scripts/restore.sh /backups/banco-AAAA-MM-DD_HHMM.dump
docker compose -f docker-compose.yml -f docker-compose.prod.yml start web
```

---

## Restauração completa (perda do servidor)

Prazo alvo: até 4 horas (RNF-013).

1. Suba uma VPS nova e repita os passos 3.1 a 3.4.
2. Traga o último backup do destino externo (`rclone copy remoto:... ./backups`).
3. Suba a pilha: `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`.
4. Restaure o banco: `docker compose ... exec db sh /app/scripts/restore.sh /backups/banco-....dump`.
5. Restaure a mídia: `tar -xzf backups/midia-....tar.gz && docker compose ... cp media/. web:/app/media/`.
6. Confira as contagens, abra o site e entre no painel.

Teste esta restauração **antes do lançamento** e **a cada trimestre** (RNF-013).

---

## O que já foi conferido no computador (31/12/2026)

| Item | Resultado |
|---|---|
| Migração SQLite → PostgreSQL | 58 registros carregados; contagens iguais nas duas bases; acentos, datas, imagens e busca conferidos |
| Suíte de testes no PostgreSQL | 383 testes, todos passando |
| Pilha com um comando | `docker compose up -d --build` sobe banco, aplicação e proxy; os três ficam saudáveis |
| Verificação de saúde | `/saude/` responde `{"estado": "ok"}`; o Docker usa a mesma rota |
| Compressão | HTML 41 KB → 6 KB; CSS do Bootstrap 189 KB → 27 KB; JS 89 KB → 24 KB |
| **RNF-002** | Com **1.000 artigos**: mediana 65 ms, p95 **125 ms**, **100%** das 300 medidas abaixo de 500 ms |
| Backup | Banco (154 KB) e mídia (3,3 MB) gerados pelo `backup.sh`, com expurgo de 14 dias |
| Restauração | Apagamos 1.000 artigos e 6 cliques e recuperamos tudo pelo `restore.sh`; site de pé em seguida |
| Dados sobrevivem à recriação | `docker compose down` + `up` mantém banco e mídia |
| Acessibilidade e SEO na pilha | 100/100 no Lighthouse |

---

## O que foi conferido na VPS (31/12/2026)

| Item | Resultado |
|---|---|
| Pilha no ar | `db`, `web` e `nginx` de pé e saudáveis, com reinício automático |
| HTTPS | Certificado do Let's Encrypt para o domínio e o `www`, válido até 31/03/2027 |
| Renovação | Ensaio (`renew --dry-run`) bem-sucedido; tarefa mensal no `cron` |
| Redirecionamentos | `http://` → `https://`; `www` → domínio sem `www` |
| Verificação de saúde | `/saude/` devolve `{"estado": "ok", "banco": "ok", "cache": "ok"}` |
| Conteúdo | 6 artigos, 12 imagens, 7 categorias e 5 páginas, com acentos e capas |
| Páginas abrindo | home, artigo, busca, categorias, sobre, contato, `sitemap.xml`, `robots.txt` |
| Painel | Login com a senha nova e `/painel/` abrindo; `/painel/` sem sessão vai para o login |
| Cabeçalhos | HSTS com `preload`, CSP com nonce, `X-Frame-Options: DENY`, `nosniff` |
| Contas | As duas de homologação desativadas; senha do superusuário trocada |
| Backup | `backup.sh` rodado à mão: banco (111 KB) e mídia (3,3 MB) gravados |
| Firewall | `ufw` ativo, só 22, 80 e 443 |
| SSH | Só por chave; senha desligada e root sem senha |

### Desempenho na VPS (RNF-002)

60 medidas em quatro páginas, com HTTPS:

| De onde | Mediana | p95 | Abaixo de 500 ms |
|---|---|---|---|
| Do próprio servidor | 73 ms | 80 ms | 100% |
| De um computador no Brasil | 392 ms | 484 ms | 100% |

O RNF-002 está cumprido, mas com pouca folga visto do Brasil: o servidor responde em
73 ms e os outros ~320 ms são rede. A VPS está num centro de dados fora da América do
Sul, e a Hostinger tem um em **Campinas**. Mudar para lá é o ganho mais barato que
sobrou — cortaria a maior parte desses 320 ms. Exige recriar a máquina, então faça
pelo roteiro de "Restauração completa", não no lançamento.

### Pendentes, por dependerem de conta em terceiros

- **Cópia dos backups para fora do servidor (RNF-013).** A linha do `rclone` está
  comentada no arquivo `cron`; falta escolher o destino e rodar `rclone config`.
  Enquanto isso, o backup mora só no servidor e não protege contra a perda dele.
- **Monitoramento externo (RNF-014).** Falta cadastrar
  <https://mundodosanimais.blog/saude/> em um serviço de verificação, a cada 5 minutos.
- **E-mail de saída (RF-013).** A conta Hostinger não tem plano de e-mail, então o
  `EMAIL_*` do `.env` está vazio: as mensagens do formulário de contato são gravadas e
  aparecem no painel, mas ninguém recebe aviso. Resolve-se contratando uma caixa para
  o domínio, ou apontando o `EMAIL_*` para outro provedor de envio.

**Pendente de medição:** a nota de desempenho do Lighthouse (RNF-001). O Lighthouse
não grava o trace neste computador (erro `NO_NAVSTART` em todas as versões testadas,
com Chrome 159). Meça na VPS, com HTTPS, assim que o site estiver no ar — é o último
item técnico do lançamento.
