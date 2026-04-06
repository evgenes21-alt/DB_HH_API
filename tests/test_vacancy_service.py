"""Тесты для сервисного слоя вакансий."""

from unittest import TestCase
from unittest.mock import Mock

from src.services.vacancy_service import VacancyService


class TestVacancyService(TestCase):
    """Тесты для класса VacancyService."""

    def setUp(self) -> None:
        """Создает сервис с подмененным API-клиентом."""
        self.api_client = Mock()
        self.service = VacancyService(self.api_client)

    def test_collect_companies(self) -> None:
        """Проверяет сбор компаний по списку employer_id."""
        self.api_client.get_employer.side_effect = [
            {"id": "1", "name": "A", "url": "url_a"},
            {"id": "2", "name": "B", "url": "url_b"},
        ]

        result = self.service.collect_companies([1, 2])

        self.assertEqual(
            result,
            [
                {"id": "1", "name": "A", "url": "url_a"},
                {"id": "2", "name": "B", "url": "url_b"},
            ],
        )
        self.assertEqual(self.api_client.get_employer.call_count, 2)
        self.api_client.get_employer.assert_any_call(1)
        self.api_client.get_employer.assert_any_call(2)

    def test_collect_vacancies(self) -> None:
        """Проверяет сбор вакансий из нескольких компаний."""
        self.api_client.get_employer_vacancies.side_effect = [
            [{"id": "10"}, {"id": "11"}],
            [{"id": "12"}],
        ]

        result = self.service.collect_vacancies([100, 200])

        self.assertEqual(result, [{"id": "10"}, {"id": "11"}, {"id": "12"}])
        self.assertEqual(self.api_client.get_employer_vacancies.call_count, 2)
        self.api_client.get_employer_vacancies.assert_any_call(100)
        self.api_client.get_employer_vacancies.assert_any_call(200)

    def test_collect_all_data(self) -> None:
        """Проверяет совместный сбор компаний и вакансий."""
        companies = [{"id": "1", "name": "A", "url": "url_a"}]
        vacancies = [{"id": "10", "name": "Python Dev"}]

        self.service.collect_companies = Mock(return_value=companies)
        self.service.collect_vacancies = Mock(return_value=vacancies)

        result = self.service.collect_all_data([1])

        self.assertEqual(result, (companies, vacancies))
        self.service.collect_companies.assert_called_once_with([1])
        self.service.collect_vacancies.assert_called_once_with([1])
