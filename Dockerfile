FROM python:3.11-slim

# Встановлюємо інструменти
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Копіюємо requirements та встановлюємо
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь код
COPY . .

# Відкриваємо порт для сайту
EXPOSE 8000

# За замовчуванням запускаємо бота, але це можна перевизначити
CMD ["python", "run.py"]