FROM python:3.11-slim

WORKDIR /app

# Устанавливаем системные зависимости
RUN apt update && apt install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*


# Устанавливаем Python пакеты
RUN pip install --no-cache-dir \
    isort \
    black \
    flake8 \
    django \
    djangorestframework \
    psycopg2-binary \
    mypy \
    pytest \
    pytest-cov \
    python-dotenv \
    smsaero-api \
    pillow \
    drf-yasg \
    djangorestframework-stubs \
    djangorestframework-simplejwt \
    django-phonenumber-field[phonenumberslite] \
    ipython \
    drf-spectacular \
    pytest-django \
    django-rest-swagger \
    gunicorn \




ENV DJANGO_SETTINGS_MODULE=config.settings
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Копируем проект
COPY . /app/

# Создаем директории для статики
RUN mkdir -p /app/static /app/statics

EXPOSE 8000

# Команда по умолчанию (может быть переопределена в docker-compose)
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]