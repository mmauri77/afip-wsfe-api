# Dockerfile
FROM ubuntu:22.04

# Instalar Python y dependencias
RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    && ln -s /usr/bin/python3 /usr/bin/python

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencias del sistema (openssl para certs si hace falta)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libxml2 libxslt1.1 libxml2-dev libxslt1-dev openssl ca-certificates git \
    swig libssl-dev build-essential curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]