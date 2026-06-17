FROM python:3.13-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y wget gnupg2 apt-transport-https ca-certificates \
        libgssapi-krb5-2 libkrb5-3 \
    && mkdir -p /usr/share/keyrings \
    && wget -qO- https://packages.microsoft.com/keys/microsoft.asc \
        | gpg --dearmor > /usr/share/keyrings/microsoft-prod.gpg \
    && wget -qO /etc/apt/sources.list.d/mssql-release.list \
        https://packages.microsoft.com/config/debian/12/prod.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17 unixodbc-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x /app/entrypoint.sh

EXPOSE 8000