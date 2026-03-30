"""Пользовательский интерфейс для работы с проектом."""

from typing import Any

from src.database.db_manager import DBManager


def print_companies_and_vacancies_count(items: list[tuple[Any, ...]]) -> None:
    """Выводит компании и количество вакансий в человекочитаемом виде.

    :param items: Список данных для вывода.

    """
    for c, v in items:
        print(f'Компания: {c}, Вакансий: {v}')


def print_all_vacancies(items: list[tuple[Any, ...]]) -> None:
    """Выводит список всех вакансий.

    :param items: Список вакансий.
    """
    #e.name as employer,
      #         v.name, v.url, v.salary_from, v.salary_to, v.currency
    for i, v in enumerate(items,1):
        id, employer, name, url, salary_from, salary_to, currency = v
        print(f'{i}. {name}')
        print(f'Компания: {employer}')
        print(f'Адрес: {url}')
        print(f'ЗП от: {salary_from}')
        print(f'ЗП до: {salary_to}')
        print(f'Валюта: {currency}')
        print()


def print_avg_salary(avg_salary: float | None) -> None:
    """Выводит среднюю зарплату по вакансиям.

    :param avg_salary: Средняя зарплата.
    """
    print(f'Средняя ЗП: {avg_salary:.2f}')


def print_vacancies_with_higher_salary(items: list[tuple[Any, ...]]) -> None:
    """Выводит вакансии с зарплатой выше средней.

    :param items: Список вакансий.
    """
    print(f'Dакансии с зарплатой выше средней: {len(items)}')
    print_all_vacancies(items)


def print_vacancies_with_keyword(items: list[tuple[Any, ...]]) -> None:
    """Выводит вакансии, найденные по ключевому слову.

    :param items: Список вакансий.
    """
    print(f'Вакансии по вашему запросу: {len(items)}')
    print_all_vacancies(items)

def run_user_interface(db_manager: DBManager) -> None:
    """Запускает пользовательское меню для работы с базой данных.

    :param db_manager: Экземпляр DBManager.
    """
    print('Вас приветствует приложение по поиску вакансий')
    print('''
            1.Все вакансии
            2.Компании и количество вакансий
            3.Cредняя зарплата по вакансиям
            4.Вакансии с зарплатой выше средней
            5.Вакансии по ключевому слову
            6.Выход
        ''')
    while True:

        choice = int(input('Введите номер действия:\n'))
        if choice == 1:
            data = db_manager.get_all_vacancies()
            print_all_vacancies(data)
        elif choice == 2:
            data = db_manager.get_companies_and_vacancies_count()
            print_companies_and_vacancies_count(data)
        elif choice == 3:
            data = db_manager.get_avg_salary()
            print_avg_salary(data)
        elif choice == 4:
            data = db_manager.get_vacancies_with_higher_salary()
            print_vacancies_with_higher_salary(data)
        elif choice == 5:

            word = input('Введите ключевое слово:')
            data = db_manager.get_vacancies_with_keyword(word)
            print_vacancies_with_keyword(data)
        elif choice == 6:
            print('До свидания!')
            break  # Выход из цикла и завершение функции
        else:
            print('Неверный ввод. Пожалуйста, введите число от 1 до 6.')