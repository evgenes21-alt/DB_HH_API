"""Класс для взаимодействия с публичным API hh.ru."""

from typing import Any

import requests


class HHAPIClient:
    """Клиент для получения данных о работодателях и вакансиях с hh.ru."""

    BASE_URL = "https://api.hh.ru"

    def __init__(self) -> None:
        """Инициализирует API-клиент."""
        pass

    def get_employer(self, employer_id: int) -> dict[str, Any]:
        """Получает данные о работодателе по его идентификатору.

        :param employer_id: Идентификатор работодателя на hh.ru.
        :return: Словарь с данными работодателя.
        """
        pass

    def get_employer_vacancies(self, employer_id: int) -> list[dict[str, Any]]:
        """Получает список вакансий работодателя.

        :param employer_id: Идентификатор работодателя на hh.ru.
        :return: Список словарей с вакансиями.
        """
        pass

    def normalize_company(self, raw_company: dict[str, Any]) -> dict[str, Any]:
        """Преобразует данные работодателя к единому формату.

        :param raw_company: Исходные данные работодателя.
        :return: Нормализованный словарь компании.
        """
        pass

    def normalize_vacancy(self, raw_vacancy: dict[str, Any]) -> dict[str, Any]:
        """Преобразует данные вакансии к единому формату.

        :param raw_vacancy: Исходные данные вакансии.
        :return: Нормализованный словарь вакансии.
        """
        pass
