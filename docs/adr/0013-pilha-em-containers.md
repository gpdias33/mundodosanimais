# ADR 0013 — Pilha em containers, com Nginx à frente do Gunicorn

- **Data:** 31/12/2026
- **Situação:** aceita
- **Requisitos:** RNF-001, RNF-002, RNF-010, RNF-013, RNF-014, RNF-016; D-07, D-20

## Contexto

Até a E5 o blog rodou com `runserver` e SQLite, por decisão de D-20. Para publicar,
são necessários banco de verdade, servidor de aplicação, HTTPS, arquivos estáticos
servidos com cache e compressão, backup e verificação de saúde — e tudo isso tem que
subir com um comando (RNF-016).

## Decisão

Três serviços no Docker Compose:

- **db** — PostgreSQL 18 com volume próprio. Em produção, **sem porta publicada**
  (RNF-010); no computador a porta sai, para facilitar a conferência.
- **web** — a aplicação com Gunicorn (3 processos, 2 linhas cada), rodando como
  usuário sem privilégio, com verificação de saúde em `/saude/`.
- **nginx** — proxy que atende HTTPS, serve `/static/` e `/media/` direto do disco e
  comprime o que faz diferença (RNF-001, RNF-002).

O arquivo base (`docker-compose.yml`) serve ao computador, em HTTP. A sobreposição
(`docker-compose.prod.yml`) muda o que é de produção: HTTPS, reinício automático e o
banco sem porta.

Um `entrypoint.sh` espera o banco responder e então migra, cria a tabela de cache e
os grupos, e coleta os estáticos. Tudo idempotente: subir de novo não quebra nada.

Backup e restauração são dois scripts no contêiner do banco, chamados pelo `cron` do
host, junto do expurgo por prazo (RN-027).

## Consequências

- Publicar e republicar é um comando só; reverter é voltar o commit e subir de novo.
- A mesma pilha roda no computador, então o que se vê local é o que vai ao ar.
- O PostgreSQL 18 quer o volume montado em `/var/lib/postgresql`, não em
  `/data` como nas versões anteriores — se mudar isso, o contêiner recusa subir.
- A cópia do backup para fora do servidor fica no `cron` do host, não no Compose:
  depende do destino que você escolher (RNF-013).
- Gunicorn com processos e linhas, sem servidor assíncrono: as páginas são
  renderizadas no servidor e as consultas são curtas. Com 1.000 artigos, o p95 ficou
  em 125 ms.
- A verificação de saúde é a mesma para o Docker e para o monitoramento externo, o
  que evita duas definições de "o site está de pé" (RNF-014).
