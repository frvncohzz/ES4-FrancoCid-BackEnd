import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
SECRET_KEY = os.environ["SECRET_KEY"]
EN_VERCEL = os.getenv("VERCEL") == "1"
DEBUG = not EN_VERCEL and os.getenv("DEBUG", "false").lower() == "true"
WSGI_APPLICATION = "fiores.wsgi.application"

def env_list(name):
    return [s.strip() for s in os.getenv(name, "").split(",") if s.strip()]

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS")
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS")
if EN_VERCEL:
    ALLOWED_HOSTS.extend(os.environ[name] for name in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL") if os.getenv(name))

if EN_VERCEL or os.getenv("DATABASE_URL"):
    import dj_database_url
    DATABASES = {"default": dj_database_url.parse(os.environ["DATABASE_URL"], ssl_require=True)}
    DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
else:
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / os.environ["SQLITE_PATH"],
        "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 15},
    }}
INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes", "corsheaders",
                  "rest_framework", "tienda"]
MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", "django.middleware.security.SecurityMiddleware",
              "django.middleware.common.CommonMiddleware"]
ROOT_URLCONF = "fiores.urls"
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_TZ = True
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework_simplejwt.authentication.JWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}
SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(minutes=30)}

