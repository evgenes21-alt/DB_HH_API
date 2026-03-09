"""Точка входа в проект."""

from dotenv import load_dotenv

from src.api.hh_api import HHAPIClient
from src.cli.interface import run_user_interface
from src.database.db_manager import DBManager
from src.services.vacancy_service import VacancyService
from src.utils.employers import EMPLOYER_IDS


def main() -> None:
    """Запускает основную логику приложения."""
    load_dotenv()

    api_client = HHAPIClient()
    vacancy_service = VacancyService(api_client=api_client)
    db_manager = DBManager()

    db_manager.create_database()
    db_manager.create_tables()

    companies, vacancies = vacancy_service.collect_all_data(EMPLOYER_IDS)

    db_manager.insert_companies(companies)
    db_manager.insert_vacancies(vacancies)

    run_user_interface(db_manager)


if __name__ == "__main__":
    main()
