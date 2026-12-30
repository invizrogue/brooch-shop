FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_DEBUG=False

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

# Hugging Face Spaces подаёт порт через переменную PORT (по умолчанию 7860)
EXPOSE 7860

CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed --if-empty && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-7860} --access-logfile - --error-logfile -"]
