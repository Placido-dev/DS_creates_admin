import sshtunnel
import pymysql
import os
import csv
from dotenv import load_dotenv
import requests
import json

# ====== Config inicial ======
load_dotenv()

ssh_host = os.getenv("SSH_HOST")
ssh_port = int(os.getenv("SSH_PORT", 22))
ssh_user = os.getenv("SSH_USER")
ssh_key_path = os.getenv("SSH_KEY_PATH")

db_host = os.getenv("DB_HOST")
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")

print("🚀 Iniciando túnel SSH e conexão...")

with sshtunnel.SSHTunnelForwarder(
    ssh_address_or_host=(ssh_host, ssh_port),
    ssh_username=ssh_user,
    ssh_pkey=ssh_key_path,
    remote_bind_address=(db_host, 3306),
    local_bind_address=("localhost", 3306)
) as tunnel:
    print("🔗 Túnel SSH estabelecido, conectando ao banco...")

    conn = pymysql.connect(
        host="localhost",
        user=db_user,
        password=db_password,
        port=tunnel.local_bind_port,
        database="dreamshaper",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )

    conn.autocommit(True)
    print("✅ Conexão ao banco estabelecida!")
    print("-" * 50)

    email = os.getenv("email") # mudar para email pedido
    subdomain = os.getenv("subdomains") # mudar para a org pedida

    def executar_query(connection, query):
        with connection.cursor() as cursor:
            print(f'Executando query: {query}')
            cursor.execute(query)
            colunas = [desc[0] for desc in cursor.description]
            resultado = cursor.fetchall()
            return resultado, colunas

    query1 = f'SELECT id FROM dreamshaper.user WHERE email = "{email}" LIMIT 1;'
    resultados1, colunas1 = executar_query(conn, query1)

    for linha in resultados1:
        for col in colunas1:
            print(f"{col}: {linha[col]}")
        print("-" * 50)

    def executar_query_2(connection, query2):
        with connection.cursor() as cursor:
            print(f'Executando a segunda query: {query2}')
            cursor.execute(query2)
            colunas2 = [desc[0] for desc in cursor.description]
            resultado2 = cursor.fetchall()
            return resultado2, colunas2
        
    query2 = f'''
    SELECT
        o.id AS organization_id,
        c.id AS cluster_id
    FROM dreamshaper.organization o
    JOIN dreamshaper.cluster c ON o.id = c.organization_id
    WHERE o.subdomain = "{subdomain}"
      AND c.deleted_at IS NULL;
    '''
    resultados2, colunas2 = executar_query_2(conn, query2)

    for linha in resultados2:
        for col in colunas2:
            print(f"{col}: {linha[col]}")
        print("-" * 50)

    csv_path = f"clusters_{subdomain}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=colunas2)
        writer.writeheader()
        writer.writerows(resultados2)
    print(f"CSV gerado: {csv_path}")

    user_id = resultados1[0]["id"]
    qtd_clusters_unicos = len({r["cluster_id"] for r in resultados2})

    print(f'Total de clusters na org: {qtd_clusters_unicos}')
    print("User ID:", user_id)
    print("-" * 50)

    # ========= CONFIG DA API =========
    api_url = os.getenv("API_URL", "https://api.dreamshaper.com/gateway")
    token = os.getenv("USER_TOKEN")
    xauth = os.getenv("XAUTH_USER_UUID")

    headers = {
        "Authorization": f"Bearer {token}",
        "X-Auth-User-UUID": xauth,
        "Content-Type": "application/json"
    }

    # ========= CHAMAR A API =========
    def criar_admin(user_id, organization_id, cluster_id):
        url = f"{api_url}/organizations/{organization_id}/clusters/{cluster_id}/administrators"

        payload = {
            "users": [
                {
                    "id": user_id,
                    "is_tutor": False
                }
            ]
        }

        # debugs
        print("-" * 70)
        print(f"Org ID: {organization_id}")
        print(f"Cluster ID: {cluster_id}")
        print("URL:", url)
        print("Payload:")
        print(json.dumps(payload, indent=2, ensure_ascii=False))

        response = requests.post(url, headers=headers, json=payload)

        print("Status:", response.status_code) # mostra o status da request
        print("Resposta:", response.text[:400])  # 400 para não poluir
        return response

    # ========= RUNNER =========
    for row in resultados2:
        org_id = row["organization_id"]
        cluster_id = row["cluster_id"]

        criar_admin(user_id, org_id, cluster_id)

    conn.close()
    print("🔚 Conexão encerrada.")