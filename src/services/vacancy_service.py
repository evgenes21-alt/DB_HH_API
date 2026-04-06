"""Сервис для сбора и подготовки данных о компаниях и вакансиях."""

from typing import Any

from src.api.hh_api import HHAPIClient


class VacancyService:
    """Сервис для получения данных о работодателях и вакансиях."""

    def __init__(self, api_client: HHAPIClient) -> None:
        """Инициализирует сервис вакансий.

        :param api_client: Экземпляр клиента hh.ru API.
        """
        self.api_client = api_client

    def collect_companies(self, employer_ids: list[int]) -> list[dict[str, Any]]:
        """Собирает данные о компаниях по списку идентификаторов.

        :param employer_ids: Список идентификаторов работодателей.
        :return: Список словарей компаний.
        """
        return [self.api_client.get_employer(e_id) for e_id in employer_ids]

    def collect_vacancies(self, employer_ids: list[int]) -> list[dict[str, Any]]:
        """Собирает данные о вакансиях по списку работодателей.

        :param employer_ids: Список идентификаторов работодателей.
        :return: Список словарей вакансий.
        """
        vacs = []
        for e_id in employer_ids:
            e_vacs = self.api_client.get_employer_vacancies(e_id)
            vacs += e_vacs
        return vacs

    def collect_all_data(
        self,
        employer_ids: list[int],
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Собирает компании и вакансии в рамках одного сценария.

        :param employer_ids: Список идентификаторов работодателей.
        :return: Кортеж из списка компаний и списка вакансий.
        """
        return self.collect_companies(employer_ids), self.collect_vacancies(
            employer_ids
        )
