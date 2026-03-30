"""Класс для взаимодействия с публичным API hh.ru."""
from http.client import responses
from pprint import pprint
from typing import Any

import requests


class HHAPIClient:
    """Клиент для получения данных о работодателях и вакансиях с hh.ru."""

    BASE_URL = "https://api.hh.ru"

    def __init__(self) -> None:
        """Инициализирует API-клиент."""

        self.session = requests.Session()
        self.session.headers.update({
            "HH-User-Agent": 'HH Api client 3.0'
        })

    def _request(self, endpoint: str, params: dict | None = None) -> dict[str, Any]:
        """Get запрос к api HH"""

        url = f'{self.BASE_URL}{endpoint}'
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()

    def get_employer(self, employer_id: int) -> dict[str, Any]:
        """Получает данные о работодателе по его идентификатору.

        :param employer_id: Идентификатор работодателя на hh.ru.
        :return: Словарь с данными работодателя.
        """
        return self.normalize_employer(self._request(f'/employers/{employer_id}'))

    def get_employer_vacancies(self, employer_id: int) -> list[dict[str, Any]]:
        """Получает список вакансий работодателя.

        :param employer_id: Идентификатор работодателя на hh.ru.
        :return: Список словарей с вакансиями.
        """
        vacancies = self._request('/vacancies/', {'employer_id': employer_id})['items']
        #return vacancies
        return list(map(self.normalize_vacancy,vacancies))
        #return [self.normalize_vacancy(v) for v in vacancies]

    def normalize_employer(self, raw_employer: dict[str, Any]) -> dict[str, Any]:
        """Преобразует данные работодателя к единому формату.

        :param raw_company: Исходные данные работодателя.
        :return: Нормализованный словарь компании.
        """
        return {
            'name': raw_employer.get('name'),
            'id': raw_employer['id'],
            'url': raw_employer.get('alternate_url')
        }


    def normalize_vacancy(self, raw_vacancy: dict[str, Any]) -> dict[str, Any]:
        """Преобразует данные вакансии к единому формату.

        :param raw_vacancy: Исходные данные вакансии.
        :return: Нормализованный словарь вакансии.
        """
        salary = raw_vacancy.get('salary') or {}
        salary_from = int(salary.get('from')) if salary.get('from') else None
        salary_to = int(salary.get('to')) if salary.get('to') else None
        currency = salary.get('currency')


        return {
            #'area': raw_vacancy.get('area')['name'],
            #'employment': raw_vacancy.get('employment')['name'],
            #'employment_form': raw_vacancy.get('employment_form')['name'],
            #'experience': raw_vacancy.get('experience')['name'],
            'salary_from': salary_from,
            'salary_to': salary_to,
            'currency': currency,
            'name': raw_vacancy.get('name'),
            'url': raw_vacancy.get('url'),
            'employer_id': raw_vacancy.get('employer')['id'],
            'id': raw_vacancy.get('id')

        }

if __name__ == '__main__':
    client = HHAPIClient()
    #pprint(client.get_employer_vacancies(1740))
    #pprint(client.normalize_vacancy(1740)[0])
    #raw_data = client.get_employer_vacancies(1740)[0]
    #pprint(client.normalize_vacancy(raw_data))
