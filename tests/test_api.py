import unittest
from unittest.mock import Mock, patch

import pytest

from src.api.hh_api import HHAPIClient


@pytest.mark.usefixtures("raw_vacancy", "normalized_vacancy")
class TestHHAPIClient(unittest.TestCase):
    def setUp(self):
        self.client = HHAPIClient()
        self.raw_vacancy = {'accept_incomplete_resumes': True,
                            'accept_labor_contract': True,
                            'accept_temporary': False,
                            'address': {'building': '16',
                                        'city': 'Москва',
                                        'description': None,
                                        'id': '158683',
                                        'lat': 55.733771,
                                        'lng': 37.587937,
                                        'metro': {'lat': 55.736163,
                                                  'line_id': '1',
                                                  'line_name': 'Сокольническая',
                                                  'lng': 37.595027,
                                                  'station_id': '1.103',
                                                  'station_name': 'Парк культуры'},
                                        'metro_stations': [{'lat': 55.736163,
                                                            'line_id': '1',
                                                            'line_name': 'Сокольническая',
                                                            'lng': 37.595027,
                                                            'station_id': '1.103',
                                                            'station_name': 'Парк культуры'}],
                                        'raw': 'Москва, улица Льва Толстого, 16',
                                        'street': 'улица Льва Толстого'},
                            'adv_context': None,
                            'adv_response_url': None,
                            'alternate_url': 'https://hh.ru/vacancy/130222058',
                            'apply_alternate_url': 'https://hh.ru/applicant/vacancy_response?vacancyId=130222058',
                            'archived': False,
                            'area': {'id': '1', 'name': 'Москва', 'url': 'https://api.hh.ru/areas/1'},
                            'branding': {'tariff': None, 'type': 'MAKEUP'},
                            'civil_law_contracts': [],
                            'contacts': None,
                            'created_at': '2026-04-02T10:05:58+0300',
                            'department': {'id': 'yandex-1740-yandex', 'name': 'Яндекс'},
                            'employer': {'accredited_it_employer': False,
                                         'alternate_url': 'https://hh.ru/employer/1740',
                                         'country_id': 1,
                                         'id': '1740',
                                         'logo_urls': {'240': 'https://img.hhcdn.ru/employer-logo/12253868.png',
                                                       '90': 'https://img.hhcdn.ru/employer-logo/12253867.png',
                                                       'original': 'https://img.hhcdn.ru/employer-logo-original/1490876.png'},
                                         'name': 'Яндекс',
                                         'trusted': True,
                                         'url': 'https://api.hh.ru/employers/1740',
                                         'vacancies_url': 'https://api.hh.ru/vacancies?employer_id=1740'},
                            'employment': {'id': 'full', 'name': 'Полная занятость'},
                            'employment_form': {'id': 'FULL', 'name': 'Полная'},
                            'experience': {'id': 'noExperience', 'name': 'Нет опыта'},
                            'fly_in_fly_out_duration': [],
                            'has_test': False,
                            'id': '130222058',
                            'insider_interview': None,
                            'internship': False,
                            'is_adv_vacancy': False,
                            'name': 'Секретарь-администратор',
                            'night_shifts': False,
                            'premium': False,
                            'professional_roles': [{'id': '110',
                                                    'name': 'Секретарь, помощник руководителя, '
                                                            'ассистент'}],
                            'published_at': '2026-04-02T10:05:58+0300',
                            'relations': [],
                            'response_letter_required': False,
                            'response_url': None,
                            'salary': {'currency': 'RUR', 'from': 75000, 'gross': True, 'to': None},
                            'salary_range': {'currency': 'RUR',
                                             'frequency': None,
                                             'from': 75000,
                                             'gross': True,
                                             'mode': {'id': 'MONTH', 'name': 'За\xa0месяц'},
                                             'to': None},
                            'schedule': {'id': 'fullDay', 'name': 'Полный день'},
                            'show_contacts': False,
                            'show_logo_in_search': True,
                            'snippet': {'requirement': 'Умение внимательно относиться к людям. '
                                                       'Доброжелательность и терпеливость. Умение '
                                                       'работать в режиме многозадачности. '
                                                       'Внимательность и последовательность в мелочах. ',
                                        'responsibility': 'Выполнение административных задач (ответы на '
                                                          'вопросы, помощь в их решении для посетителей '
                                                          'и сотрудников компании, сопровождение '
                                                          'кадрового документооборота). '},
                            'sort_point_distance': None,
                            'type': {'id': 'open', 'name': 'Открытая'},
                            'url': 'https://api.hh.ru/vacancies/130222058?host=hh.ru',
                            'work_format': [{'id': 'ON_SITE', 'name': 'На\xa0месте работодателя'}],
                            'work_schedule_by_days': [{'id': 'FIVE_ON_TWO_OFF', 'name': '5/2'}],
                            'working_days': [],
                            'working_hours': [{'id': 'HOURS_8', 'name': '8\xa0часов'}],
                            'working_time_intervals': [],
                            'working_time_modes': []}
        self.normalized_vacancy = {'currency': 'RUR',
                                   'employer_id': '1740',
                                   'id': '130222058',
                                   'name': 'Секретарь-администратор',
                                   'salary_from': 75000,
                                   'salary_to': None,
                                   'url': 'https://api.hh.ru/vacancies/130222058?host=hh.ru'}

    def test_set_headers(self):
        self.assertIn("HH-User-Agent", self.client.session.headers)

    def test_request_returns_json(self):
        mock_response = Mock()
        mock_response.json.return_value = {"items": []}
        with patch.object(self.client.session, "get", return_value=mock_response) as mock_get:
            response = self.client._request('/vacancies')
        self.assertEqual(response, {"items": []})

    def test_normalize_vacancy(self):
        self.assertEqual(self.client.normalize_vacancy(self.raw_vacancy), self.normalized_vacancy)
