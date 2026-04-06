"""Классы для работы с PostgreSQL и выполнения SQL-запросов."""

import os
from pprint import pprint
from typing import Any, Iterable, Optional

import psycopg2
from psycopg2.extensions import connection
from psycopg2.extensions import cursor

from src.database import queries


class BaseDBManager:
    """Базовый класс для подключения к PostgreSQL и подготовки структуры БД."""

    def __init__(self) -> None:
        """Инициализирует параметры подключения к базе данных."""
        self.config = self._load_db_config()

    def _load_db_config(self) -> dict[str, Any]:
        """Загружает конфигурацию БД из переменных окружения.

        :return: Словарь с параметрами подключения.
        """
        config = {
            "dbname": os.getenv("DB_NAME"),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
            "host": os.getenv("DB_HOST"),
            "port": os.getenv("DB_PORT"),
        }
        return config

    def _connect(self) -> connection:
        """Создает подключение к PostgreSQL.

        :return: Объект подключения psycopg2.
        """
        connection = psycopg2.connect(**self.config)
        return connection

    def _get_cursor(self) -> tuple[connection, cursor]:
        """Возвращает подключение и курсор для работы с БД.


        :return: Кортеж из подключения и курсора.
        """
        con = self._connect()  # подключение
        cur = con.cursor()  # курсор
        return con, cur

    def execute(
        self,
        query: str,
        data: Optional[Iterable[str]] = None,
        fetchone: bool = False,
        fetchall: bool = False,
    ) -> None | list[tuple[Any, ...]]:
        """
        Выполняет запрос к базе данных
        """
        con, cur = self._get_cursor()
        try:
            cur.execute(query, data)
            if fetchone:
                return cur.fetchone()
            if fetchall:
                return cur.fetchall()
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            cur.close()
            con.close()

    def create_database(self) -> None:
        """Создает базу данных, если она еще не существует."""
        self.execute(f"CREATE DATABASE {self.config['dbname']}")

    def create_tables(self) -> None:
        """Создает таблицы employers и vacancies в базе данных."""
        self.execute(queries.CREATE_TABLE_EMPLOYER)
        self.execute(queries.CREATE_TABLE_VACANCY)

    def insert_companies(self, companies: list[dict[str, Any]]) -> None:
        """Добавляет компании в таблицу employers.

        :param companies: Список словарей компаний.
        """
        for c in companies:
            self.execute(queries.INSERT_EMPLOYER, [c["id"], c["name"], c["url"]])

    def insert_vacancies(self, vacancies: list[dict[str, Any]]) -> None:
        """Добавляет вакансии в таблицу vacancies.

        :param vacancies: Список словарей вакансий.
        """
        for v in vacancies:
            self.execute(
                queries.INSERT_VACANCY,
                [
                    v["id"],
                    v["name"],
                    v["url"],
                    v["employer_id"],
                    v["salary_from"],
                    v["salary_to"],
                    v["currency"],
                ],
            )


class DBManager(BaseDBManager):
    """Класс для получения данных из БД по вакансиям и работодателям."""

    def get_companies_and_vacancies_count(self) -> list[tuple[Any, ...]]:
        """Получает список компаний и количество вакансий у каждой.

        :return: Список кортежей с названием компании и количеством вакансий.
        """
        return self.execute(queries.GET_EMPLOYERS_VACANCY_COUNT, fetchall=True)

    def get_all_vacancies(self) -> list[tuple[Any, ...]]:
        """Получает список всех вакансий с информацией о компании и зарплате.

        :return: Список кортежей с данными вакансий.
        """
        return self.execute(queries.GET_ALL_VACANCIES, fetchall=True)

    def get_avg_salary(self) -> float | None:
        """Получает среднюю зарплату по всем вакансиям.

        :return: Средняя зарплата или None.
        """
        return self.execute(queries.GET_AVG_SALARY, fetchone=True)[0]

    def get_vacancies_with_higher_salary(self) -> list[tuple[Any, ...]]:
        """Получает вакансии с зарплатой выше средней.

        :return: Список кортежей с данными вакансий.
        """
        return self.execute(queries.GET_HIGHER_SALARY, fetchall=True)

    def get_vacancies_with_keyword(self, keyword: str) -> list[tuple[Any, ...]]:
        """Получает вакансии, в названии которых есть переданное слово.

        :param keyword: Ключевое слово для поиска.
        :return: Список кортежей с найденными вакансиями.
        """
        return self.execute(
            queries.GET_VACANCY_BY_KEYWORD, data=[f"%{keyword}%"], fetchall=True
        )
