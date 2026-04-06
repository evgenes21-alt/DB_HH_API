"""Тесты для клиента API hh.ru."""

from unittest import TestCase
from unittest.mock import Mock, patch

from src.api.hh_api import HHAPIClient


class TestHHAPIClient(TestCase):
    """Тесты для класса HHAPIClient."""

    def setUp(self) -> None:
        """Создает экземпляр клиента перед каждым тестом."""
        self.client = HHAPIClient()

    def test_init_sets_hh_user_agent_header(self) -> None:
        """Проверяет, что заголовок HH-User-Agent установлен."""
        self.assertIn("HH-User-Agent", self.client.session.headers)
        self.assertEqual(
            self.client.session.headers["HH-User-Agent"],
            "HH Api client 3.0",
        )

    def test_request_returns_json(self) -> None:
        """Проверяет, что _request возвращает JSON из ответа."""
        mock_response = Mock()
        mock_response.json.return_value = {"items": []}

        with patch.object(self.client.session, "get", return_value=mock_response) as mock_get:
            result = self.client._request("/vacancies", params={"page": 0})

        self.assertEqual(result, {"items": []})
        mock_get.assert_called_once_with(
            "https://api.hh.ru/vacancies",
            params={"page": 0},
        )
        mock_response.raise_for_status.assert_called_once()

    def test_get_employer_calls_request_and_normalizes_result(self) -> None:
        """Проверяет, что get_employer получает и нормализует работодателя."""
        raw_employer = {
            "id": "1740",
            "name": "Яндекс",
            "alternate_url": "https://hh.ru/employer/1740",
        }

        with patch.object(self.client, "_request", return_value=raw_employer) as mock_request:
            result = self.client.get_employer(1740)

        self.assertEqual(
            result,
            {
                "name": "Яндекс",
                "id": "1740",
                "url": "https://hh.ru/employer/1740",
            },
        )
        mock_request.assert_called_once_with("/employers/1740")

    def test_get_employer_vacancies_returns_normalized_items(self) -> None:
        """Проверяет, что вакансии работодателя нормализуются."""
        payload = {"items": [{"id": "1"}, {"id": "2"}]}

        with patch.object(self.client, "_request", return_value=payload) as mock_request:
            with patch.object(
                self.client,
                "normalize_vacancy",
                side_effect=[{"id": "1", "name": "A"}, {"id": "2", "name": "B"}],
            ) as mock_normalize:
                result = self.client.get_employer_vacancies(1740)

        self.assertEqual(result, [{"id": "1", "name": "A"}, {"id": "2", "name": "B"}])
        mock_request.assert_called_once_with("/vacancies/", {"employer_id": 1740})
        self.assertEqual(mock_normalize.call_count, 2)

    def test_normalize_employer(self) -> None:
        """Проверяет нормализацию работодателя."""
        raw_employer = {
            "id": "1740",
            "name": "Яндекс",
            "alternate_url": "https://hh.ru/employer/1740",
        }

        result = self.client.normalize_employer(raw_employer)

        self.assertEqual(
            result,
            {
                "name": "Яндекс",
                "id": "1740",
                "url": "https://hh.ru/employer/1740",
            },
        )

    def test_normalize_vacancy_with_salary(self) -> None:
        """Проверяет нормализацию вакансии с зарплатой."""
        raw_vacancy = {
            "id": "130222058",
            "name": "Секретарь-администратор",
            "url": "https://api.hh.ru/vacancies/130222058?host=hh.ru",
            "employer": {"id": "1740"},
            "salary": {
                "currency": "RUR",
                "from": 75000,
                "to": None,
            },
        }

        result = self.client.normalize_vacancy(raw_vacancy)

        self.assertEqual(
            result,
            {
                "salary_from": 75000,
                "salary_to": None,
                "currency": "RUR",
                "name": "Секретарь-администратор",
                "url": "https://api.hh.ru/vacancies/130222058?host=hh.ru",
                "employer_id": "1740",
                "id": "130222058",
            },
        )

    def test_normalize_vacancy_without_salary(self) -> None:
        """Проверяет нормализацию вакансии без зарплаты."""
        raw_vacancy = {
            "id": "130222059",
            "name": "Python Developer",
            "url": "https://api.hh.ru/vacancies/130222059?host=hh.ru",
            "employer": {"id": "3529"},
            "salary": None,
        }

        result = self.client.normalize_vacancy(raw_vacancy)

        self.assertEqual(
            result,
            {
                "salary_from": None,
                "salary_to": None,
                "currency": None,
                "name": "Python Developer",
                "url": "https://api.hh.ru/vacancies/130222059?host=hh.ru",
                "employer_id": "3529",
                "id": "130222059",
            },
        )
