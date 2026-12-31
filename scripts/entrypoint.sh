#!/bin/sh
# Preparo do contêiner da aplicação (E6).
#
# Espera o banco responder, aplica as migrações, cria a tabela de cache e os grupos,
# e coleta os estáticos no volume que o Nginx serve. Tudo é idempotente: subir de
# novo não estraga nada.
set -e

echo "[entrypoint] aguardando o banco..."
python - <<'PY'
import os
import sys
import time

import psycopg

dsn = (
    f"host={os.environ.get('POSTGRES_HOST', 'db')} "
    f"port={os.environ.get('POSTGRES_PORT', '5432')} "
    f"dbname={os.environ.get('POSTGRES_DB', 'mundodosanimais')} "
    f"user={os.environ.get('POSTGRES_USER', 'mundodosanimais')} "
    f"password={os.environ.get('POSTGRES_PASSWORD', '')}"
)

for tentativa in range(1, 61):
    try:
        with psycopg.connect(dsn, connect_timeout=3):
            print(f"[entrypoint] banco respondeu na tentativa {tentativa}")
            break
    except Exception as erro:  # noqa: BLE001 - qualquer falha aqui é "ainda não subiu"
        if tentativa == 60:
            print(f"[entrypoint] banco não respondeu: {erro}", file=sys.stderr)
            raise
        time.sleep(2)
PY

echo "[entrypoint] migrações"
python manage.py migrate --noinput

echo "[entrypoint] tabela de cache"
python manage.py createcachetable

echo "[entrypoint] grupos de acesso"
python manage.py create_groups --verbosity 0

echo "[entrypoint] estáticos"
python manage.py collectstatic --noinput --clear

echo "[entrypoint] pronto: $*"
exec "$@"
