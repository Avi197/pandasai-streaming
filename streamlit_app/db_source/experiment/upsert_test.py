# import hashlib
# import pandas as pd
# from sqlalchemy import create_engine
# from sqlalchemy.dialects.postgresql import insert
# from sqlalchemy.dialects.postgresql import insert as pg_insert
#
# # 1) CONFIGURE your DB
# DB_URL = "postgresql://you:secret@localhost:5432/yourdb"
# engine = create_engine(DB_URL)
# TABLE_NAME = "sale_customers"
#
#
# # 2) Hash-detection: adds a `data_hash` column to df
# def add_data_hash(df: pd.DataFrame, pkeys: list[str]) -> pd.DataFrame:
#     def mk_hash(row):
#         parts = []
#         for col, val in row.items():
#             if col in pkeys:
#                 continue
#             if pd.isna(val):
#                 parts.append("")
#             elif hasattr(val, "isoformat"):
#                 parts.append(val.isoformat())
#             else:
#                 parts.append(str(val))
#         return hashlib.md5("||".join(parts).encode("utf-8")).hexdigest()
#
#     df = df.copy()
#     df["data_hash"] = df.apply(mk_hash, axis=1)
#     return df
#
#
# # 3) The upsert “method” for pandas.to_sql
#
# def upsert_method(sqltable, conn, keys, data_iter):
#     # 1) Rebuild rows as list of dicts
#     rows = [dict(zip(keys, row)) for row in data_iter]
#
#     # 2) Grab the real SA Table
#     sa_table = sqltable.table
#
#     # 3) Build your Insert(...) with values(rows)
#     stmt = pg_insert(sa_table).values(rows)
#
#     # 4) Define your PKs and which columns to update
#     pkeys = ["sale_id", "customer_id"]
#     update_cols = {
#         col: stmt.excluded[col]
#         for col in keys
#         if col not in pkeys
#     }
#
#     # 5) Only update when the hash has changed
#     where_clause = sa_table.c.data_hash.is_distinct_from(
#         stmt.excluded.data_hash
#     )
#
#     # 6) Assemble ON CONFLICT DO UPDATE
#     upsert = stmt.on_conflict_do_update(
#         index_elements=pkeys,
#         set_=update_cols,
#         where=where_clause
#     )
#
#     # 7) Execute the upsert
#     conn.execute(upsert)
#
#
# # 4) Put it all together
# if __name__ == "__main__":
#     # --- load your DataFrame however you like; e.g. from JSON/API/etc
#     df: pd.DataFrame = pd.read_json("response.json")  # or however you get it
#
#     # --- no renaming, no column-dropping: use df.columns as-is
#     pkeys = ["sale_id", "customer_id"]
#     df = add_data_hash(df, pkeys)
#
#     # --- now upsert via to_sql
#     df.to_sql(
#         TABLE_NAME,
#         engine,
#         if_exists="append",  # append so INSERT ... ON CONFLICT works
#         index=False,
#         method=upsert_method
#     )
#
#     print("✅ Upsert complete (only new/changed rows were written).")
