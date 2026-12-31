#!/bin/sh
# Restauração do banco a partir de uma cópia (RNF-013).
#
#   docker compose exec db /backups/restore.sh /backups/banco-2026-12-31_0300.dump
#
# A restauração **apaga e recria** o conteúdo do banco. A aplicação deve estar
# parada: `docker compose stop web`.
set -e

ARQUIVO="$1"
BANCO="${POSTGRES_DB:-mundodosanimais}"
USUARIO="${POSTGRES_USER:-mundodosanimais}"

if [ -z "$ARQUIVO" ]; then
    echo "uso: restore.sh /backups/banco-AAAA-MM-DD_HHMM.dump" >&2
    exit 1
fi

if [ ! -f "$ARQUIVO" ]; then
    echo "arquivo não encontrado: $ARQUIVO" >&2
    exit 1
fi

echo "[restore] restaurando $ARQUIVO em $BANCO"
pg_restore --username="$USUARIO" --dbname="$BANCO" \
           --clean --if-exists --no-owner --exit-on-error "$ARQUIVO"

echo "[restore] concluído. Confira as contagens antes de subir a aplicação:"
psql --username="$USUARIO" --dbname="$BANCO" -c "
    SELECT 'artigos' AS tabela, count(*) FROM articles_article
    UNION ALL SELECT 'imagens', count(*) FROM images_mediaimage
    UNION ALL SELECT 'usuários', count(*) FROM authentication_user
    UNION ALL SELECT 'cliques', count(*) FROM analytics_productclick;"
