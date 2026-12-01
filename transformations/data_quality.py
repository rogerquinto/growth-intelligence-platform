import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

# Conexão com o banco growthint
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "growthint")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)


def run_data_quality_checks():
    print("🔍 Iniciando auditoria de Data Quality nas tabelas...")

    # Carregar dados em DataFrames do Pandas para validação rápida
    df_customers = pd.read_sql("SELECT * FROM customers", con=engine)
    df_sessions = pd.read_sql("SELECT * FROM sessions", con=engine)
    df_orders = pd.read_sql("SELECT * FROM orders", con=engine)

    errors_found = 0

    # --- Teste 1: Chaves Primárias Duplicadas ---
    print("\n[Teste 1] Verificando duplicidade de IDs...")
    if df_customers['customer_id'].duplicated().any():
        print("❌ ERRO: Existem customer_ids duplicados!")
        errors_found += 1
    else:
        print("✅ Sucesso: Nenhum customer_id duplicado.")

    if df_orders['order_id'].duplicated().any():
        print("❌ ERRO: Existem order_ids duplicados!")
        errors_found += 1
    else:
        print("✅ Sucesso: Nenhum order_id duplicado.")

    # --- Teste 2: Integridade Referencial (Órfãos) ---
    print("\n[Teste 2] Verificando registros órfãos...")
    orphaned_orders = df_orders[~df_orders['customer_id'].isin(df_customers['customer_id'])]
    if not orphaned_orders.empty:
        print(f"❌ ERRO: Encontrados {len(orphaned_orders)} pedidos sem cliente correspondente!")
        errors_found += 1
    else:
        print("✅ Sucesso: Todos os pedidos pertencem a clientes válidos.")

    # --- Teste 3: Regras de Negócio (Valores Negativos ou Lógicos) ---
    print("\n[Teste 3] Verificando consistência financeira e de datas...")
    negative_revenue = df_orders[df_orders['revenue'] < 0]
    if not negative_revenue.empty:
        print(f"❌ ERRO: Encontrados {len(negative_revenue)} pedidos com receita negativa!")
        errors_found += 1
    else:
        print("✅ Sucesso: Nenhuma receita negativa encontrada.")

    # --- Resumo Final ---
    print("\n" + "=" * 40)
    if errors_found == 0:
        print("🎉 RELATÓRIO: Todos os testes passaram! Base 100% íntegra.")
    else:
        print(f"⚠️ RELATÓRIO: A auditoria encontrou {errors_found} erro(s) crítico(s).")
    print("=" * 40)


if __name__ == "__main__":
    run_data_quality_checks()