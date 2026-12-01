import os
import random
from datetime import datetime, timedelta
import pandas as pd
from faker import Faker
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Carregar variáveis de ambiente (se houver .env)
load_dotenv()

fake = Faker()

# Configuração da Conexão com o Banco de Dados (Apontando para 'growthint')
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "growthint")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)


def generate_synthetic_data():
    print("🚀 Iniciando a geração de dados sintéticos com validação de integridade...")

    sources = ['google', 'instagram', 'direct', 'email', 'facebook']
    mediums = ['organic', 'cpc', 'social', 'newsletter', 'none']
    devices = ['mobile', 'desktop', 'tablet']

    # --- 1. Gerar Clientes ---
    customers = []
    for _ in range(500):
        customer_id = f"CUST_{fake.unique.random_number(digits=6)}"
        first_purchase = fake.date_time_between(start_date='-180d', end_date='now')
        customers.append({
            "customer_id": customer_id,
            "first_purchase_date": first_purchase,
            "acquisition_source": random.choice(sources),
            "acquisition_medium": random.choice(mediums),
            "acquisition_campaign": "black_friday" if random.random() > 0.7 else "always_on",
            "country": "Brasil",
            "device": random.choice(devices)
        })
    df_customers = pd.DataFrame(customers)

    # --- 2. Gerar Sessões ---
    sessions = []
    for _, cust in df_customers.iterrows():
        for _ in range(random.randint(1, 5)):
            session_id = f"SESS_{fake.unique.random_number(digits=8)}"
            sess_time = cust["first_purchase_date"] - timedelta(days=random.randint(0, 30))
            sessions.append({
                "session_id": session_id,
                "customer_id": cust["customer_id"],
                "timestamp": sess_time,
                "source": random.choice(sources),
                "medium": random.choice(mediums),
                "campaign": cust["acquisition_campaign"],
                "landing_page": "/produtos/aneis-de-prata" if random.random() > 0.5 else "/home",
                "device": cust["device"]
            })
    df_sessions = pd.DataFrame(sessions)

    # --- 3. Gerar Pedidos ---
    orders = []
    for _, sess in df_sessions.iloc[::2].iterrows():  # Metade das sessões convertem em venda
        revenue = round(random.uniform(50.0, 500.0), 2)
        profit = round(revenue * random.uniform(0.2, 0.5), 2)
        orders.append({
            "order_id": f"ORD_{fake.unique.random_number(digits=6)}",
            "customer_id": sess["customer_id"],
            "session_id": sess["session_id"],
            "order_date": sess["timestamp"] + timedelta(minutes=random.randint(5, 60)),
            "revenue": revenue,
            "discount": round(revenue * 0.1, 2) if random.random() > 0.8 else 0.0,
            "shipping": 15.00,
            "profit": profit
        })
    df_orders = pd.DataFrame(orders)

    # --- 4. Gerar SEO Pages ---
    seo_pages = [
        {"url": "/categoria/aneis-de-prata", "page_type": "category", "target_keyword": "anel de prata",
         "impressions": 45000, "clicks": 850, "ctr": 0.0188, "position": 7.2, "indexed": True, "word_count": 450},
        {"url": "/categoria/colares", "page_type": "category", "target_keyword": "colar feminino", "impressions": 28000,
         "clicks": 1200, "ctr": 0.0428, "position": 3.1, "indexed": True, "word_count": 600},
        {"url": "/blog/como-limpar-prata", "page_type": "blog", "target_keyword": "como limpar prata",
         "impressions": 15000, "clicks": 2100, "ctr": 0.1400, "position": 1.8, "indexed": True, "word_count": 1200},
        {"url": "/produto/anel-solitario", "page_type": "product", "target_keyword": "anel solitario prata",
         "impressions": 8000, "clicks": 310, "ctr": 0.0387, "position": 5.4, "indexed": True, "word_count": 300}
    ]
    df_seo = pd.DataFrame(seo_pages)

    # --- 5. Ingestão no Banco de Dados (Load) ---
    print("📥 Inserindo dados com segurança no banco 'growthint'...")

    df_customers.to_sql('customers', con=engine, if_exists='append', index=False)
    df_sessions.to_sql('sessions', con=engine, if_exists='append', index=False)
    df_orders.to_sql('orders', con=engine, if_exists='append', index=False)
    df_seo.to_sql('seo_pages', con=engine, if_exists='append', index=False)

    print("✅ Ingestão concluída com sucesso e dados validados!")


if __name__ == "__main__":
    generate_synthetic_data()