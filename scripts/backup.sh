#!/bin/sh
# Backup diário do banco e da mídia (RNF-013).
#
# Roda dentro do contêiner do banco (tem o pg_dump) e grava em /backups, que é um
# volume do servidor. A cópia para fora do servidor é o passo seguinte, feito pelo
# `cron` do host com `rclone`/`rsync` — veja docs/e6-roteiro.md.
#
# Guarda 14 dias (RNF-013) e apaga o que passar disso.
set -e

DESTINO="${BACKUP_DIR:-/backups}"
DIAS="${BACKUP_RETENTION_DAYS:-14}"
AGORA=$(date +%Y-%m-%d_%H%M)
BANCO="${POSTGRES_DB:-mundodosanimais}"
USUARIO="${POSTGRES_USER:-mundodosanimais}"

mkdir -p "$DESTINO"

echo "[backup] banco -> $DESTINO/banco-$AGORA.dump"
pg_dump --username="$USUARIO" --dbname="$BANCO" --format=custom --no-owner \
        --file="$DESTINO/banco-$AGORA.dump"

if [ -d /app/media ]; then
    echo "[backup] mídia -> $DESTINO/midia-$AGORA.tar.gz"
    tar -czf "$DESTINO/midia-$AGORA.tar.gz" -C /app media
fi

echo "[backup] apagando cópias com mais de $DIAS dias"
find "$DESTINO" -name 'banco-*.dump' -mtime "+$DIAS" -delete
find "$DESTINO" -name 'midia-*.tar.gz' -mtime "+$DIAS" -delete

echo "[backup] concluído em $(date '+%d/%m/%Y %H:%M')"
ls -lh "$DESTINO" | tail -5
