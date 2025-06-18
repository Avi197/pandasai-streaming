import traceback

from db_source import engine
from db_source.sql import make_upsert_method
from service.data_api_service import call_data_api_dsb09
from service.preprocess_service import extract_acctnos, get_all_data_from_chunks, \
    preprocess_stock_data_to_df, preprocess_cust_data_to_df
from utils.llm_utils.fields_dsb09 import columns
from sqlalchemy import MetaData, Table, select, func
from sqlalchemy.dialects.postgresql import insert


def api_data_to_db(sale_id, relation_code, engine):
    data_cust = call_data_api_dsb09(sale_ids=[str(sale_id)], fields=list(columns.keys()),
                                    relation_code=relation_code)

    list_acctno = extract_acctnos(data_cust)
    list_acctno_no_dup = list(dict.fromkeys(list_acctno))
    stock_data = get_all_data_from_chunks(list_acctno_no_dup)

    df_cust_data = preprocess_cust_data_to_df(sale_id, data_cust)
    cust_data_upsert = make_upsert_method(pkeys=["sale_id", "acctno", "custid", "user_id", "acctno_type"])
    df_cust_data.to_sql(
        "sale_cust_info",
        engine,
        schema="public",
        if_exists="append",  # append so INSERT ... ON CONFLICT works
        index=False,
        method=cust_data_upsert
    )

    df_stock_data = preprocess_stock_data_to_df(stock_data)
    stock_data_upsert = make_upsert_method(pkeys=["user_id", "acctno", "custid", "symbol"])
    df_stock_data.to_sql(
        "stock_data",
        engine,
        schema="public",
        if_exists="append",  # append so INSERT ... ON CONFLICT works
        index=False,
        method=stock_data_upsert
    )


# engine = create_engine(DB_URL)
meta = MetaData()
user_login_tracker = Table("user_login_tracker", meta, autoload_with=engine, schema="public")


def get_db_today(conn):
    return conn.execute(select(func.current_date())).scalar()


def should_fetch(sale_id: str, relation_code: str, conn, today) -> bool:
    """Return True if there’s no record for (sale_id, relation_code) today,
    or if login_date < today."""
    row = conn.execute(
        select(user_login_tracker.c.login_date)
        .where(
            (user_login_tracker.c.sale_id == sale_id) &
            (user_login_tracker.c.relation_code == relation_code)
        )
        .with_for_update()
    ).fetchone()

    return (row is None) or (row.login_date < today)


def up_date(sale_id: str, relation_code: str, conn, today):
    stmt = (
        insert(user_login_tracker)
        .values(
            sale_id=sale_id,
            relation_code=relation_code,
            login_date=today
        )
        .on_conflict_do_update(
            index_elements=["sale_id", "relation_code"],
            set_={"login_date": today}
        )
    )
    conn.execute(stmt)
