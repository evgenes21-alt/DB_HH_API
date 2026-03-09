"""Классы для работы с PostgreSQL и выполнения SQL-запросов."""

from typing import Any

import psycopg2
from psycopg2.extensions import connection
from psycopg2.extensions import cursor


class BaseDBManager:
    """Базовый класс для подключения к PostgreSQL и подготовки структуры БД."""

    def __init__(self) -> None:
        """Инициализирует параметры подключения к базе данных."""
        pass

    def _load_db_config(self) -> dict[str, Any]:
        """Загружает конфигурацию БД из переменных окружения.

        :return: Словарь с параметрами подключения.
        """
        pass

    def _connect(self, db_name: str | None = None) -> connection:
        """Создает подключение к PostgreSQL.

        :param db_name: Имя базы данных для подключения.
        :return: Объект подключения psycopg2.
        """
        pass

    def _get_cursor(self, db_name: str | None = None) -> tuple[connection, cursor]:
        """Возвращает подключение и курсор для работы с БД.

        :param db_name: Имя базы данных для подключения.
        :return: Кортеж из подключения и курсора.
        """
        pass

    def create_database(self) -> None:
        """Создает базу данных, если она еще не существует."""
        pass

    def create_tables(self) -> None:
        """Создает таблицы employers и vacancies в базе данных."""
        pass

    def insert_companies(self, companies: list[dict[str, Any]]) -> None:
        """Добавляет компании в таблицу employers.

        :param companies: Список словарей компаний.
        """
        pass

    def insert_vacancies(self, vacancies: list[dict[str, Any]]) -> None:
        """Добавляет вакансии в таблицу vacancies.

        :param vacancies: Список словарей вакансий.
        """
        pass


class DBManager(BaseDBManager):
    """Класс для получения данных из БД по вакансиям и работодателям."""

    def get_companies_and_vacancies_count(self) -> list[tuple[Any, ...]]:
        """Получает список компаний и количество вакансий у каждой.

        :return: Список кортежей с названием компании и количеством вакансий.
        """
        pass

    def get_all_vacancies(self) -> list[tuple[Any, ...]]:
        """Получает список всех вакансий с информацией о компании и зарплате.

        :return: Список кортежей с данными вакансий.
        """
        pass

    def get_avg_salary(self) -> float | None:
        """Получает среднюю зарплату по всем вакансиям.

        :return: Средняя зарплата или None.
        """
        pass

    def get_vacancies_with_higher_salary(self) -> list[tuple[Any, ...]]:
        """Получает вакансии с зарплатой выше средней.

        :return: Список кортежей с данными вакансий.
        """
        pass

    def get_vacancies_with_keyword(self, keyword: str) -> list[tuple[Any, ...]]:
        """Получает вакансии, в названии которых есть переданное слово.

        :param keyword: Ключевое слово для поиска.
        :return: Список кортежей с найденными вакансиями.
        """
        pass
