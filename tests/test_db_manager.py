"""Тесты для менеджера БД."""

import sys
import types

if "psycopg2" not in sys.modules:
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


import os
from unittest import TestCase
from unittest.mock import Mock, patch

from src.database.db_manager import DBManager
from src.database import queries


class TestDBManager(TestCase):
    """Тесты для BaseDBManager и DBManager."""

    def setUp(self) -> None:
        """Подготавливает окружение и экземпляр менеджера БД."""
        self.env_patcher = patch.dict(
            os.environ,
            {
                "DB_NAME": "hh_vacancies",
                "DB_USER": "postgres",
                "DB_PASSWORD": "postgres",
                "DB_HOST": "localhost",
                "DB_PORT": "5432",
            },
            clear=True,
        )
        self.env_patcher.start()
        self.addCleanup(self.env_patcher.stop)
        self.db_manager = DBManager()

    def test_load_db_config(self) -> None:
        """Проверяет чтение конфигурации из переменных окружения."""
        self.assertEqual(
            self.db_manager.config,
            {
                "dbname": "hh_vacancies",
                "user": "postgres",
                "password": "postgres",
                "host": "localhost",
                "port": "5432",
            },
        )

    @patch("src.database.db_manager.psycopg2.connect")
    def test_connect(self, mock_connect: Mock) -> None:
        """Проверяет создание подключения через psycopg2.connect."""
        fake_connection = Mock()
        mock_connect.return_value = fake_connection

        result = self.db_manager._connect()

        self.assertEqual(result, fake_connection)
        mock_connect.assert_called_once_with(**self.db_manager.config)

    @patch("src.database.db_manager.psycopg2.connect")
    def test_get_cursor_returns_connection_and_cursor(self, mock_connect: Mock) -> None:
        """Проверяет, что _get_cursor возвращает подключение и курсор."""
        fake_connection = Mock()
        fake_cursor = Mock()
        fake_connection.cursor.return_value = fake_cursor
        mock_connect.return_value = fake_connection

        connection, cursor = self.db_manager._get_cursor()

        self.assertEqual(connection, fake_connection)
        self.assertEqual(cursor, fake_cursor)
        fake_connection.cursor.assert_called_once()

    def test_execute_commits_transaction(self) -> None:
        """Проверяет commit при обычном выполнении запроса."""
        fake_connection = Mock()
        fake_cursor = Mock()

        with patch.object(self.db_manager, "_get_cursor", return_value=(fake_connection, fake_cursor)):
            result = self.db_manager.execute("SELECT 1")

        self.assertIsNone(result)
        fake_cursor.execute.assert_called_once_with("SELECT 1", None)
        fake_connection.commit.assert_called_once()
        fake_connection.rollback.assert_not_called()
        fake_cursor.close.assert_called_once()
        fake_connection.close.assert_called_once()

    def test_execute_returns_fetchone(self) -> None:
        """Проверяет возврат одной строки."""
        fake_connection = Mock()
        fake_cursor = Mock()
        fake_cursor.fetchone.return_value = (123.45,)

        with patch.object(self.db_manager, "_get_cursor", return_value=(fake_connection, fake_cursor)):
            result = self.db_manager.execute("SELECT AVG(...)", fetchone=True)

        self.assertEqual(result, (123.45,))
        fake_cursor.fetchone.assert_called_once()
        fake_connection.commit.assert_not_called()

    def test_execute_returns_fetchall(self) -> None:
        """Проверяет возврат всех строк."""
        fake_connection = Mock()
        fake_cursor = Mock()
        fake_cursor.fetchall.return_value = [("A", 2), ("B", 3)]

        with patch.object(self.db_manager, "_get_cursor", return_value=(fake_connection, fake_cursor)):
            result = self.db_manager.execute("SELECT * FROM employers", fetchall=True)

        self.assertEqual(result, [("A", 2), ("B", 3)])
        fake_cursor.fetchall.assert_called_once()
        fake_connection.commit.assert_not_called()

    def test_execute_rolls_back_on_error(self) -> None:
        """Проверяет rollback при исключении."""
        fake_connection = Mock()
        fake_cursor = Mock()
        fake_cursor.execute.side_effect = RuntimeError("db error")

        with patch.object(self.db_manager, "_get_cursor", return_value=(fake_connection, fake_cursor)):
            with self.assertRaises(RuntimeError):
                self.db_manager.execute("BROKEN QUERY")

        fake_connection.rollback.assert_called_once()
        fake_connection.commit.assert_not_called()
        fake_cursor.close.assert_called_once()
        fake_connection.close.assert_called_once()

    def test_create_database_uses_dbname_from_config(self) -> None:
        """Проверяет запрос на создание базы данных."""
        with patch.object(self.db_manager, "execute") as mock_execute:
            self.db_manager.create_database()

        mock_execute.assert_called_once_with("CREATE DATABASE hh_vacancies")

    def test_create_tables_executes_both_queries(self) -> None:
        """Проверяет создание обеих таблиц."""
        with patch.object(self.db_manager, "execute") as mock_execute:
            self.db_manager.create_tables()

        self.assertEqual(mock_execute.call_count, 2)
        mock_execute.assert_any_call(queries.CREATE_TABLE_EMPLOYER)
        mock_execute.assert_any_call(queries.CREATE_TABLE_VACANCY)

    def test_insert_companies_executes_insert_for_each_company(self) -> None:
        """Проверяет вставку компаний по одной."""
        companies = [
            {"id": 1, "name": "A", "url": "url_a"},
            {"id": 2, "name": "B", "url": "url_b"},
        ]

        with patch.object(self.db_manager, "execute") as mock_execute:
            self.db_manager.insert_companies(companies)

        self.assertEqual(mock_execute.call_count, 2)
        mock_execute.assert_any_call(queries.INSERT_EMPLOYER, [1, "A", "url_a"])
        mock_execute.assert_any_call(queries.INSERT_EMPLOYER, [2, "B", "url_b"])

    def test_insert_vacancies_executes_insert_for_each_vacancy(self) -> None:
        """Проверяет вставку вакансий по одной."""
        vacancies = [
            {
                "id": 10,
                "name": "Python Dev",
                "url": "url_10",
                "employer_id": 1,
                "salary_from": 100000,
                "salary_to": 200000,
                "currency": "RUR",
            },
            {
                "id": 11,
                "name": "Data Engineer",
                "url": "url_11",
                "employer_id": 2,
                "salary_from": None,
                "salary_to": 250000,
                "currency": "RUR",
            },
        ]

        with patch.object(self.db_manager, "execute") as mock_execute:
            self.db_manager.insert_vacancies(vacancies)

        self.assertEqual(mock_execute.call_count, 2)
        mock_execute.assert_any_call(
            queries.INSERT_VACANCY,
            [10, "Python Dev", "url_10", 1, 100000, 200000, "RUR"],
        )
        mock_execute.assert_any_call(
            queries.INSERT_VACANCY,
            [11, "Data Engineer", "url_11", 2, None, 250000, "RUR"],
        )

    def test_get_companies_and_vacancies_count(self) -> None:
        """Проверяет вызов execute для количества вакансий по компаниям."""
        expected = [("Яндекс", 5)]

        with patch.object(self.db_manager, "execute", return_value=expected) as mock_execute:
            result = self.db_manager.get_companies_and_vacancies_count()

        self.assertEqual(result, expected)
        mock_execute.assert_called_once_with(queries.GET_EMPLOYERS_VACANCY_COUNT, fetchall=True)

    def test_get_all_vacancies(self) -> None:
        """Проверяет вызов execute для получения всех вакансий."""
        expected = [(1, "Яндекс", "Python Developer", "url", 100000, 200000, "RUR")]

        with patch.object(self.db_manager, "execute", return_value=expected) as mock_execute:
            result = self.db_manager.get_all_vacancies()

        self.assertEqual(result, expected)
        mock_execute.assert_called_once_with(queries.GET_ALL_VACANCIES, fetchall=True)

    def test_get_avg_salary(self) -> None:
        """Проверяет возврат среднего значения зарплаты."""
        with patch.object(self.db_manager, "execute", return_value=(150000.0,)) as mock_execute:
            result = self.db_manager.get_avg_salary()

        self.assertEqual(result, 150000.0)
        mock_execute.assert_called_once_with(queries.GET_AVG_SALARY, fetchone=True)

    def test_get_vacancies_with_higher_salary(self) -> None:
        """Проверяет вызов execute для вакансий выше средней зарплаты."""
        expected = [("Яндекс", "Senior Python Developer", "url", 250000, 350000, "RUR")]

        with patch.object(self.db_manager, "execute", return_value=expected) as mock_execute:
            result = self.db_manager.get_vacancies_with_higher_salary()

        self.assertEqual(result, expected)
        mock_execute.assert_called_once_with(queries.GET_HIGHER_SALARY, fetchall=True)

    def test_get_vacancies_with_keyword(self) -> None:
        """Проверяет передачу ключевого слова в запрос."""
        expected = [(1, "Python Developer", "url", 100000, 200000, "RUR")]

        with patch.object(self.db_manager, "execute", return_value=expected) as mock_execute:
            result = self.db_manager.get_vacancies_with_keyword("python")

        self.assertEqual(result, expected)
        mock_execute.assert_called_once_with(
            queries.GET_VACANCY_BY_KEYWORD,
            data=["%python%"],
            fetchall=True,
        )
