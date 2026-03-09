"""Пользовательский интерфейс для работы с проектом."""

from typing import Any

from src.database.db_manager import DBManager


def print_companies_and_vacancies_count(items: list[tuple[Any, ...]]) -> None:
    """Выводит компании и количество вакансий в человекочитаемом виде.

    :param items: Список данных для вывода.
    """
    pass


def print_all_vacancies(items: list[tuple[Any, ...]]) -> None:
    """Выводит список всех вакансий.

    :param items: Список вакансий.
    """
    pass


def print_avg_salary(avg_salary: float | None) -> None:
    """Выводит среднюю зарплату по вакансиям.

    :param avg_salary: Средняя зарплата.
    """
    pass


def print_vacancies_with_higher_salary(items: list[tuple[Any, ...]]) -> None:
    """Выводит вакансии с зарплатой выше средней.

    :param items: Список вакансий.
    """
    pass


def print_vacancies_with_keyword(items: list[tuple[Any, ...]]) -> None:
    """Выводит вакансии, найденные по ключевому слову.

    :param items: Список вакансий.
    """
    pass


def run_user_interface(db_manager: DBManager) -> None:
    """Запускает пользовательское меню для работы с базой данных.

    :param db_manager: Экземпляр DBManager.
    """
    pass
