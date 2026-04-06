"""Тесты для CLI-интерфейса."""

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

from src.cli.interface import (
    print_all_vacancies,
    print_avg_salary,
    print_companies_and_vacancies_count,
    print_vacancies_with_higher_salary,
    print_vacancies_with_keyword,
    run_user_interface,
)


class TestPrintFunctions(TestCase):
    """Тесты для функций вывода."""

    @patch("builtins.print")
    def test_print_companies_and_vacancies_count(self, mock_print: Mock) -> None:
        """Проверяет формат вывода компаний и количества вакансий."""
        print_companies_and_vacancies_count([("Яндекс", 5), ("Сбер", 3)])

        mock_print.assert_any_call("Компания: Яндекс, Вакансий: 5")
        mock_print.assert_any_call("Компания: Сбер, Вакансий: 3")
        self.assertEqual(mock_print.call_count, 2)

    @patch("builtins.print")
    def test_print_all_vacancies(self, mock_print: Mock) -> None:
        """Проверяет формат вывода списка вакансий."""
        items = [
            (1, "Яндекс", "Python Developer", "https://hh.ru/vacancy/1", 100000, 200000, "RUR")
        ]

        print_all_vacancies(items)

        mock_print.assert_any_call("1. Python Developer")
        mock_print.assert_any_call("Компания: Яндекс")
        mock_print.assert_any_call("Адрес: https://hh.ru/vacancy/1")
        mock_print.assert_any_call("ЗП от: 100000")
        mock_print.assert_any_call("ЗП до: 200000")
        mock_print.assert_any_call("Валюта: RUR")

    @patch("builtins.print")
    def test_print_avg_salary(self, mock_print: Mock) -> None:
        """Проверяет формат вывода средней зарплаты."""
        print_avg_salary(123456.789)

        mock_print.assert_called_once_with("Средняя ЗП: 123456.79")

    @patch("src.cli.interface.print_all_vacancies")
    @patch("builtins.print")
    def test_print_vacancies_with_higher_salary(
        self,
        mock_print: Mock,
        mock_print_all_vacancies: Mock,
    ) -> None:
        """Проверяет обертку для вывода вакансий выше средней зарплаты."""
        items = [("Яндекс", "Senior Python Developer", "url", 250000, 350000, "RUR")]

        print_vacancies_with_higher_salary(items)

        mock_print.assert_called_once_with("Dакансии с зарплатой выше средней: 1")
        mock_print_all_vacancies.assert_called_once_with(items)

    @patch("src.cli.interface.print_all_vacancies")
    @patch("builtins.print")
    def test_print_vacancies_with_keyword(
        self,
        mock_print: Mock,
        mock_print_all_vacancies: Mock,
    ) -> None:
        """Проверяет обертку для вывода вакансий по ключевому слову."""
        items = [(1, "Яндекс", "Python Developer", "url", 100000, 200000, "RUR")]

        print_vacancies_with_keyword(items)

        mock_print.assert_called_once_with("Вакансии по вашему запросу: 1")
        mock_print_all_vacancies.assert_called_once_with(items)


class TestRunUserInterface(TestCase):
    """Тесты для пользовательского меню."""

    @patch("src.cli.interface.print_all_vacancies")
    @patch("builtins.input", side_effect=["1", "6"])
    @patch("builtins.print")
    def test_run_user_interface_all_vacancies(
        self,
        mock_print: Mock,
        mock_input: Mock,
        mock_print_all_vacancies: Mock,
    ) -> None:
        """Проверяет сценарий показа всех вакансий и выхода."""
        db_manager = Mock()
        db_manager.get_all_vacancies.return_value = [
            (1, "Яндекс", "Python Developer", "url", 100000, 200000, "RUR")
        ]

        run_user_interface(db_manager)

        db_manager.get_all_vacancies.assert_called_once()
        mock_print_all_vacancies.assert_called_once()
        mock_print.assert_any_call("До свидания!")

    @patch("src.cli.interface.print_companies_and_vacancies_count")
    @patch("builtins.input", side_effect=["2", "6"])
    @patch("builtins.print")
    def test_run_user_interface_companies_count(
        self,
        mock_print: Mock,
        mock_input: Mock,
        mock_print_companies: Mock,
    ) -> None:
        """Проверяет сценарий показа компаний и количества вакансий."""
        db_manager = Mock()
        db_manager.get_companies_and_vacancies_count.return_value = [("Яндекс", 5)]

        run_user_interface(db_manager)

        db_manager.get_companies_and_vacancies_count.assert_called_once()
        mock_print_companies.assert_called_once_with([("Яндекс", 5)])
        mock_print.assert_any_call("До свидания!")

    @patch("src.cli.interface.print_avg_salary")
    @patch("builtins.input", side_effect=["3", "6"])
    @patch("builtins.print")
    def test_run_user_interface_avg_salary(
        self,
        mock_print: Mock,
        mock_input: Mock,
        mock_print_avg: Mock,
    ) -> None:
        """Проверяет сценарий показа средней зарплаты."""
        db_manager = Mock()
        db_manager.get_avg_salary.return_value = 125000.0

        run_user_interface(db_manager)

        db_manager.get_avg_salary.assert_called_once()
        mock_print_avg.assert_called_once_with(125000.0)
        mock_print.assert_any_call("До свидания!")

    @patch("src.cli.interface.print_vacancies_with_keyword")
    @patch("builtins.input", side_effect=["5", "python", "6"])
    @patch("builtins.print")
    def test_run_user_interface_keyword_search(
        self,
        mock_print: Mock,
        mock_input: Mock,
        mock_print_keyword: Mock,
    ) -> None:
        """Проверяет сценарий поиска по ключевому слову."""
        db_manager = Mock()
        db_manager.get_vacancies_with_keyword.return_value = [
            (1, "Яндекс", "Python Developer", "url", 100000, 200000, "RUR")
        ]

        run_user_interface(db_manager)

        db_manager.get_vacancies_with_keyword.assert_called_once_with("python")
        mock_print_keyword.assert_called_once()
        mock_print.assert_any_call("До свидания!")

    @patch("builtins.input", side_effect=["9", "6"])
    @patch("builtins.print")
    def test_run_user_interface_invalid_choice(
        self,
        mock_print: Mock,
        mock_input: Mock,
    ) -> None:
        """Проверяет обработку неверного пункта меню."""
        db_manager = Mock()

        run_user_interface(db_manager)

        mock_print.assert_any_call("Неверный ввод. Пожалуйста, введите число от 1 до 6.")
        mock_print.assert_any_call("До свидания!")
