FROM mcr.microsoft.com/devcontainers/python:3.11-bullseye

# Java нужна Apache Spark
RUN apt-get update && apt-get install -y openjdk-17-jdk && rm -rf /var/lib/apt/lists/*

# Зависимости Python
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
