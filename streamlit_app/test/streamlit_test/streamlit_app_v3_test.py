import pandasai as pai

import app_config
from streamlit_app.service.data_api_service import call_data_api_dsb09
from service.preprocess_service import extract_acctnos, preprocess_cust_data, get_all_data_from_chunks, preprocess_stock
from utils.llm_utils.fields_dsb09 import columns

import pandas as pd
from sqlalchemy import create_engine, text


# 1. Call your function
#    Suppose it returns: [{"id":1,"name":"Alice"}, {"id":2,"name":"Bob"}]
def df_to_postgres(df, table_name):
    # df = pd.json_normalize(json_data)

    # 2. Connect
    engine = create_engine(
        "postgresql+psycopg2://myuser:mypass@localhost:5432/mydb"
    )

    # 3. Remember how many rows you expect
    expected = len(df)

    try:
        # 4. Write to SQL
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",  # or "append"
            index=False,
            method="multi"
        )
    except Exception as e:
        print("❌ Load failed:", e)
    else:
        # 5. Confirm by querying back the row count
        with engine.begin() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM your_table"))
            actual = result.scalar()
        if actual == expected:
            print(f"✅ Load succeeded: {actual} rows written.")
        else:
            print(f"⚠️ Partial load: expected {expected} rows, but got {actual}.")


def load_data_to_postgres():
    data_cust = call_data_api_dsb09(sale_ids=[str(91481419041601)], fields=list(columns.keys()),
                                    relation_code="CAREBY")

    list_acctno = extract_acctnos(data_cust)
    list_acctno_no_dup = list(dict.fromkeys(list_acctno))

    # df_cust_data = pd.DataFrame(data_cust)
    df_cust_data = pd.json_normalize(data_cust)
    df_cust_data = preprocess_cust_data(df_cust_data)
    df_stock = get_all_data_from_chunks(list_acctno_no_dup)
    df_stock = preprocess_stock(df_stock)

    df_to_postgres(df_cust_data, "cust_info")

    df_to_postgres(df_stock, "stock_cust_owned")


# DB_CONFIG = {
#     "host": os.getenv("DB_HOST", "localhost"),
#     "port": int(os.getenv("DB_PORT", 5432)),
#     "user": os.getenv("DB_USER", "myuser"),
#     "password": os.getenv("DB_PASS", "mypass"),
#     "database": os.getenv("DB_NAME", "mydb"),
# }

# cust_info_table = pai.create(
#     path="data-ai/sale-cust-info",  # unique identifier in your workspace
#     description=cust_description_str,
#     source={
#         "type": "postgres",
#         "connection": DB_CONFIG,
#         "table": "cust_info"
#         # no WHERE clause here since you want the full table
#     }
# )

# stock_customer_owned_table = pai.create(
#     path="data-ai/stock-data",               # unique identifier in your workspace
#     description=stock_description_str,
#     source={
#         "type": "postgres",
#         "connection": DB_CONFIG,
#         "table": "stock_cust_owned"
#         # no WHERE clause here since you want the full table
#     }
# )
from pandasai_litellm import LiteLLM

# llm = OpenAI(
#     api_token="",
#     # model="gpt-4o-mini"
# )

# llm = LiteLLM(model="ollama_chat/gemma3:12b", api_base="http://10.40.0.118:5000")

llm = LiteLLM(model="gpt-4.1-nano", api_key=app_config.settings.OPENAI_KEY)
# from litellm import completion
#
# response = completion(
#     model="ollama_chat/llama2",
#     messages=[{ "content": "respond in 20 words. who are you?","role": "user"}],
# )
# print(response)

pai.config.set({
    "llm": llm,
    "save_logs": True,
    "verbose": False,
    "enable_cache": False,
    "max_retries": 2,
    "temperature": 0,
    "seed": 26
})

cust_info = pai.load("data-ai/sale-cust-info")
stock_cust_owned = pai.load("data-ai/stock-data")


prompt = """
"""
result = pai.chat("Tìm cho tôi tập khách hàng có tổng tài sản ròng trên 1 tỷ và nắm giữ mã VND", cust_info, stock_cust_owned)

# TODO: trông oke đấy, lấy thằng này ốp sang đi
