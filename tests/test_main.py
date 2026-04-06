"""Тесты для main.py."""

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


from unittest import TestCase
from unittest.mock import Mock, patch

import main
from src.utils.employers import EMPLOYER_IDS


class TestMain(TestCase):
    """Тесты для функции main."""

    @patch("main.run_user_interface")
    @patch("main.DBManager")
    @patch("main.VacancyService")
    @patch("main.HHAPIClient")
    @patch("main.load_dotenv")
    def test_main_orchestrates_dependencies(
        self,
        mock_load_dotenv: Mock,
        mock_hh_api_client_class: Mock,
        mock_vacancy_service_class: Mock,
        mock_db_manager_class: Mock,
        mock_run_user_interface: Mock,
    ) -> None:
        """Проверяет, что main связывает все зависимости в один сценарий."""
        api_client = mock_hh_api_client_class.return_value
        vacancy_service = mock_vacancy_service_class.return_value
        db_manager = mock_db_manager_class.return_value

        companies = [{"id": 1, "name": "Яндекс", "url": "url_a"}]
        vacancies = [
            {
                "id": 10,
                "name": "Python Developer",
                "url": "url_10",
                "employer_id": 1,
                "salary_from": 100000,
                "salary_to": 200000,
                "currency": "RUR",
            }
        ]
        vacancy_service.collect_all_data.return_value = (companies, vacancies)

        main.main()

        mock_load_dotenv.assert_called_once()
        mock_hh_api_client_class.assert_called_once()
        mock_vacancy_service_class.assert_called_once_with(api_client=api_client)
        mock_db_manager_class.assert_called_once()

        db_manager.create_tables.assert_called_once()
        vacancy_service.collect_all_data.assert_called_once_with(EMPLOYER_IDS)
        db_manager.insert_companies.assert_called_once_with(companies)
        db_manager.insert_vacancies.assert_called_once_with(vacancies)
        mock_run_user_interface.assert_called_once_with(db_manager)
