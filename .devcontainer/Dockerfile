FROM mcr.microsoft.com/devcontainers/python:3.11-bullseye

# Устанавливаем Java (JDK) для Apache Spark
RUN apt-get update && apt-get install -y openjdk-17-jdk

# Устанавливаем Python-зависимости
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
