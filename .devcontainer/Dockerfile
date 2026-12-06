FROM mcr.microsoft.com/devcontainers/python:3.11-bookworm

# Удаляем проблемный репозиторий Yarn
RUN rm -f /etc/apt/sources.list.d/yarn.list

# Устанавливаем Java (для Spark) и PostgreSQL (для базы данных)
RUN apt-get update && export DEBIAN_FRONTEND=noninteractive \
    && apt-get install -y openjdk-17-jdk postgresql postgresql-contrib \
    && apt-get clean -y && rm -rf /var/lib/apt/lists/*

# Устанавливаем Python-зависимости
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
