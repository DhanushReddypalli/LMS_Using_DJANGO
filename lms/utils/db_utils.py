"""Shared database helpers (query patterns, connection info)."""

from django.db import connection


def db_vendor():
    return connection.vendor


def table_exists(table_name: str) -> bool:
    return table_name in connection.introspection.table_names()
