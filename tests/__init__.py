"""Пакет с тестами проекта.

Добавляет минимальные заглушки для внешних зависимостей,
если они не установлены в окружении запуска тестов.
"""

from __future__ import annotations

import sys
import types


try:
    import psycopg2  # noqa: F401
except ModuleNotFoundError:
    fake_psycopg2 = types.ModuleType("psycopg2")
    fake_extensions = types.ModuleType("psycopg2.extensions")

    class _FakeConnection:
        def cursor(self):
            return None

    class _FakeCursor:
        pass

    def _fake_connect(*args, **kwargs):
        return _FakeConnection()

    fake_psycopg2.connect = _fake_connect
    fake_extensions.connection = _FakeConnection
    fake_extensions.cursor = _FakeCursor

    sys.modules["psycopg2"] = fake_psycopg2
    sys.modules["psycopg2.extensions"] = fake_extensions


try:
    import dotenv  # noqa: F401
except ModuleNotFoundError:
    fake_dotenv = types.ModuleType("dotenv")

    def _fake_load_dotenv(*args, **kwargs):
        return None

    fake_dotenv.load_dotenv = _fake_load_dotenv
    sys.modules["dotenv"] = fake_dotenv
