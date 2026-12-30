"""
Configuração do projeto Mundo dos Animais.

Único arquivo de configuração, lido a partir de variáveis de ambiente (RNF-010).
Nenhum segredo fica versionado: veja .env.example.
"""

import os
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

RUNNING_TESTS = 'test' in sys.argv

ENV_FILE = BASE_DIR / '.env'

load_dotenv(ENV_FILE)

# Sem .env e sem nada no ambiente, o projeto para aqui com uma instrução em vez de
# um erro de variável faltando lá na frente.
if not ENV_FILE.exists() and 'DEBUG' not in os.environ and not RUNNING_TESTS:
    raise ImproperlyConfigured(
        'Arquivo .env não encontrado em '
        f'{ENV_FILE}.\n\n'
        'Crie o seu a partir do modelo, na pasta do projeto:\n'
        '    Windows:      copy .env.example .env\n'
        '    Linux/macOS:  cp .env.example .env\n\n'
        'O modelo já vem pronto para rodar no seu computador (DEBUG=True e SQLite). '
        'Veja o README.'
    )


def env(name, default=None, required=False):
    """Lê uma variável de ambiente, com valor padrão opcional."""
    value = os.environ.get(name, default)
    if required and not value:
        raise ImproperlyConfigured(
            f'A variável de ambiente {name} é obrigatória quando DEBUG=False. '
            f'Preencha {name} no arquivo .env (modelo em .env.example).'
        )
    return value


def env_bool(name, default=False):
    """Lê uma variável de ambiente como verdadeiro ou falso."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on', 'sim')


def env_list(name, default=''):
    """Lê uma variável de ambiente como lista separada por vírgulas."""
    raw = os.environ.get(name, default) or ''
    return [item.strip() for item in raw.split(',') if item.strip()]


# -----------------------------------------------------------------------------
# Básico
# -----------------------------------------------------------------------------

DEBUG = env_bool('DEBUG', default=False)

# Obrigatória em produção. No ambiente local e nos testes vale a chave descartável.
SECRET_KEY = (
    env('SECRET_KEY', required=not (DEBUG or RUNNING_TESTS))
    or 'insecure-somente-para-desenvolvimento'
)

ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', default='localhost,127.0.0.1')

CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS')

ROOT_URLCONF = 'app.urls'

WSGI_APPLICATION = 'app.wsgi.application'

ASGI_APPLICATION = 'app.asgi.application'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SITE_NAME = env('SITE_NAME', default='Mundo dos Animais')

SITE_URL = env('SITE_URL', default='http://localhost:8000')


# -----------------------------------------------------------------------------
# Aplicações
# -----------------------------------------------------------------------------

DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.sitemaps',
    'django.contrib.staticfiles',
]

LOCAL_APPS = [
    'authentication',
    'categories',
    'tags',
    'authors',
    'images',
    'articles',
    'pages',
    'contacts',
    'marketplaces',
    'products',
    'analytics',
]

INSTALLED_APPS = DJANGO_APPS + LOCAL_APPS

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'app.middleware.SecurityHeadersMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Por último: só age quando nada mais respondeu, convertendo 404 em 301 (RF-038).
    'pages.middleware.RedirectFallbackMiddleware',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'app' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'app.context_processors.site',
                'app.context_processors.security',
            ],
            # `app` é o projeto, não um app instalado: a biblioteca de tags é
            # registrada à mão para que `{% load design %}` funcione.
            'libraries': {
                'design': 'app.templatetags.design',
            },
        },
    },
]


# -----------------------------------------------------------------------------
# Banco de dados
# SQLite da E0 à E5; PostgreSQL só na E6 (D-20). Escolhido por variável de ambiente.
# -----------------------------------------------------------------------------

DB_ENGINE = env('DB_ENGINE', default='sqlite')

if DB_ENGINE == 'postgresql':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': env('POSTGRES_DB', default='mundodosanimais'),
            'USER': env('POSTGRES_USER', default='mundodosanimais'),
            'PASSWORD': env('POSTGRES_PASSWORD', required=True),
            'HOST': env('POSTGRES_HOST', default='localhost'),
            'PORT': env('POSTGRES_PORT', default='5432'),
            'CONN_MAX_AGE': int(env('POSTGRES_CONN_MAX_AGE', default='60')),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': Path(env('SQLITE_PATH', default=str(BASE_DIR / 'db.sqlite3'))),
            'OPTIONS': {'transaction_mode': 'IMMEDIATE'},
        }
    }


# -----------------------------------------------------------------------------
# Cache
# Tabela no próprio banco (seção 10). Nos testes, memória, para dispensar a tabela.
# -----------------------------------------------------------------------------

if RUNNING_TESTS:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'mundodosanimais',
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
            'LOCATION': 'cache_table',
        }
    }


# -----------------------------------------------------------------------------
# Autenticação
# -----------------------------------------------------------------------------

AUTH_USER_MODEL = 'authentication.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 10},
    },
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LOGIN_URL = 'login'

LOGIN_REDIRECT_URL = 'panel_home'

LOGOUT_REDIRECT_URL = 'home'

SESSION_COOKIE_AGE = int(env('SESSION_COOKIE_AGE', default='43200'))

SESSION_EXPIRE_AT_BROWSER_CLOSE = True

# Bloqueio temporário do login (RNF-007).
LOGIN_ATTEMPT_LIMIT = int(env('LOGIN_ATTEMPT_LIMIT', default='5'))

LOGIN_ATTEMPT_WINDOW = int(env('LOGIN_ATTEMPT_WINDOW', default='900'))

# Nos testes, um algoritmo rápido: a suíte cria muitas contas e o algoritmo real
# é lento de propósito. Fora dos testes, vale o padrão do Django.
if RUNNING_TESTS:
    PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']


# -----------------------------------------------------------------------------
# Internacionalização
# Datas gravadas em UTC e exibidas em America/Sao_Paulo (seção 10).
# -----------------------------------------------------------------------------

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = 'America/Sao_Paulo'

USE_I18N = True

USE_TZ = True


# -----------------------------------------------------------------------------
# Arquivos estáticos e mídia
# -----------------------------------------------------------------------------

STATIC_URL = 'static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = [BASE_DIR / 'app' / 'static']

MEDIA_URL = 'media/'

MEDIA_ROOT = Path(env('MEDIA_ROOT', default=str(BASE_DIR / 'media')))

# O manifesto exige collectstatic, então só entra fora do ambiente local e dos testes.
STATICFILES_BACKEND = (
    'django.contrib.staticfiles.storage.StaticFilesStorage'
    if DEBUG or RUNNING_TESTS
    else 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'
)

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': STATICFILES_BACKEND,
    },
}

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024


# -----------------------------------------------------------------------------
# E-mail
# -----------------------------------------------------------------------------

if DEBUG:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
else:
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

EMAIL_HOST = env('EMAIL_HOST', default='')

EMAIL_PORT = int(env('EMAIL_PORT', default='587'))

EMAIL_HOST_USER = env('EMAIL_HOST_USER', default='')

EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', default='')

EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', default=True)

DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='nao-responda@mundodosanimais.blog')

CONTACT_EMAIL = env('CONTACT_EMAIL', default=DEFAULT_FROM_EMAIL)


# -----------------------------------------------------------------------------
# Segurança
# DEBUG desligado em produção; cookies e redirecionamento só fora do local (RNF-010).
# -----------------------------------------------------------------------------

SECURE_CONTENT_TYPE_NOSNIFF = True

# A política de conteúdo pode rodar em modo de observação enquanto se ajusta uma
# integração nova; o padrão é bloquear (RNF-008).
CSP_REPORT_ONLY = env_bool('CSP_REPORT_ONLY', default=False)

SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'

SECURE_REFERRER_POLICY = 'same-origin'

X_FRAME_OPTIONS = 'DENY'

if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool('SECURE_SSL_REDIRECT', default=True)
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(env('SECURE_HSTS_SECONDS', default='31536000'))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True


# -----------------------------------------------------------------------------
# Log
# Falhas são registradas em log, nunca ignoradas (seção 10).
# -----------------------------------------------------------------------------

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {
            'format': '{asctime} {levelname} {name} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': env('LOG_LEVEL', default='INFO'),
    },
    'loggers': {
        'django.request': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
    },
}
