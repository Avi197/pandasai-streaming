from datetime import date
from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    Date, Text, select, insert, func
)

from sqlalchemy.dialects.postgresql import insert as pg_insert


class UserLoginTracker:
    def __init__(self):
        meta = MetaData()
        self.table = Table(
            "user_login_tracker", meta,
            Column("sale_id", Text, primary_key=True),
            Column("relation_code", Text, primary_key=True),
            Column("login_date", Date),
        )

    def should_fetch(self, conn, sale_id: str, relation_code: str, today: date) -> bool:
        stmt = (
            select(self.table.c.login_date)
            .where(
                (self.table.c.sale_id == sale_id) &
                (self.table.c.relation_code == relation_code)
            )
            .with_for_update()
        )
        row = conn.execute(stmt).fetchone()
        return (row is None) or (row.login_date < today)

    def mark_fetched(self, conn, sale_id: str, relation_code: str, today: date) -> None:
        stmt = (
            pg_insert(self.table)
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


def get_db_today(conn) -> date:
    return conn.execute(select(func.current_date())).scalar()


def make_upsert_method(pkeys, hash_col="data_hash"):
    """
    Returns a `to_sql(method=…)` callback that upserts on `pkeys`
    and only updates when `hash_col` has actually changed.
    """

    def upsert_method(sqltable, conn, keys, data_iter):
        # 1) Pack rows into dicts
        rows = [dict(zip(keys, row)) for row in data_iter]

        # 2) Get the real SQLAlchemy Table
        sa_table = sqltable.table

        # 3) Build INSERT … VALUES (…)
        stmt = pg_insert(sa_table).values(rows)

        # 4) Prepare the SET dict of all non-PK cols
        update_cols = {
            col: stmt.excluded[col]
            for col in keys
            if col not in pkeys
        }

        # 5) Only fire UPDATE when the hash really changed
        where_clause = sa_table.c[hash_col].is_distinct_from(
            stmt.excluded[hash_col]
        )

        # 6) Assemble ON CONFLICT DO UPDATE
        upsert = stmt.on_conflict_do_update(
            index_elements=pkeys,
            set_=update_cols,
            where=where_clause
        )

        # 7) Execute it once per batch
        conn.execute(upsert)

    return upsert_method
