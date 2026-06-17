import pyodbc
import os
import sys

try:
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=' + os.environ['DB_HOST'] + ',' + os.environ['DB_PORT'] + ';'
        'UID=' + os.environ['DB_USER'] + ';'
        'PWD=' + os.environ['DB_PASSWORD'] + ';'
        'TrustServerCertificate=yes;'
    )
    conn.close()
    sys.exit(0)
except Exception as e:
    print(f'Erro: {e}', file=sys.stderr)
    sys.exit(1)