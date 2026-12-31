# Imagem da aplicação (E6).
#
# Duas etapas: a primeira instala as dependências em um ambiente virtual, a segunda
# leva só o que roda. Assim a imagem final não carrega compilador nem cache do pip.
#
# O processo roda como usuário sem privilégio (RNF-010).

FROM python:3.13-slim AS dependencias

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# `psycopg[binary]` traz a biblioteca pronta; o resto é Python puro.
COPY requirements.txt requirements_prod.txt ./
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip \
    && /opt/venv/bin/pip install -r requirements_prod.txt


FROM python:3.13-slim AS aplicacao

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    DJANGO_SETTINGS_MODULE=app.settings

# `curl` serve à verificação de saúde do contêiner (RNF-014).
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 blog

COPY --from=dependencias /opt/venv /opt/venv

WORKDIR /app
COPY --chown=blog:blog . .

# As pastas servidas pelo Nginx moram em volumes; aqui só garantimos que existam.
RUN mkdir -p /app/staticfiles /app/media /app/backups \
    && chown -R blog:blog /app/staticfiles /app/media /app/backups \
    && chmod +x /app/scripts/*.sh

USER blog

EXPOSE 8000

ENTRYPOINT ["/app/scripts/entrypoint.sh"]
CMD ["gunicorn", "app.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--threads", "2", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
