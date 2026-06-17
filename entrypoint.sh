#!/bin/bash

echo "Aguardando o SQL Server inicializar..."

until python /app/wait_for_db.py 2>/dev/null
do
    echo "SQL Server ainda não está pronto — aguardando 2 segundos..."
    sleep 2
done

echo "SQL Server pronto!"

echo "Criando banco de dados se necessário..."
python -c "
import pyodbc, os
conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};SERVER=' + os.environ['DB_HOST'] + ',' + os.environ['DB_PORT'] + ';UID=' + os.environ['DB_USER'] + ';PWD=' + os.environ['DB_PASSWORD'] + ';TrustServerCertificate=yes;'
)
conn.autocommit = True
cursor = conn.cursor()
cursor.execute(\"IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = '\" + os.environ['DB_NAME'] + \"') CREATE DATABASE [\" + os.environ['DB_NAME'] + \"]\")
conn.close()
print('Banco de dados verificado!')
"

echo "Rodando migrations..."
python manage.py migrate

echo "Subindo o servidor Django..."
python manage.py runserver 0.0.0.0:8000