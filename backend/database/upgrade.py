"""Additive V3.2 upgrade. All PostgreSQL changes share one transaction."""

from sqlalchemy import inspect
from backend.database.base import Base
import backend.models  # register all tables
from backend.core.catalog import seed


def initialize(engine):
    with engine.begin() as conn:
        pg = conn.dialect.name == "postgresql"
        if pg:
            conn.exec_driver_sql("SET LOCAL lock_timeout = '10s'")
            conn.exec_driver_sql("SELECT pg_advisory_xact_lock(3260041)")
        Base.metadata.create_all(conn)
        seed(conn)
        timestamp = "TIMESTAMPTZ" if pg else "DATETIME"
        changes = {
            "users": {"created_at": timestamp},
            "business_profiles": {
                "industry_key": "VARCHAR REFERENCES industry_themes(industry_key)",
                "is_published": "BOOLEAN NOT NULL DEFAULT FALSE",
                "updated_at": timestamp,
            },
            "orders_payments": {
                "template_id": "INTEGER REFERENCES templates(id)",
                "user_id": "INTEGER REFERENCES users(id)",
                "created_at": timestamp,
            },
        }
        inspector = inspect(conn)
        for table, columns in changes.items():
            existing = {c["name"] for c in inspector.get_columns(table)}
            for name, definition in columns.items():
                if name not in existing:
                    conn.exec_driver_sql(
                        f"ALTER TABLE {table} ADD COLUMN {name} {definition}"
                    )
                    backfill(conn, name)


def backfill(conn, name):
    # Leave unknown historical dates NULL. Never rewrite existing profile JSON.
    if name == "industry_key":
        conn.exec_driver_sql(
            "UPDATE business_profiles SET industry_key = data ->> 'industry' "
            "WHERE (data ->> 'industry') IN (SELECT industry_key FROM industry_themes)"
        )
    elif name == "is_published":
        conn.exec_driver_sql(
            "UPDATE business_profiles SET is_published = TRUE WHERE slug IS NOT NULL "
            "AND id IN (SELECT site FROM orders_payments WHERE status = 'paid')"
        )
    elif name == "template_id":
        conn.exec_driver_sql(
            "UPDATE orders_payments SET template_id = tier + 1 WHERE tier BETWEEN 0 AND 3"
        )
    elif name == "user_id":
        conn.exec_driver_sql(
            "UPDATE orders_payments SET user_id = "
            "(SELECT owner FROM business_profiles WHERE id = orders_payments.site)"
        )
