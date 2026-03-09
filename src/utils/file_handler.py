"""Функции для работы с файлами проекта."""

from pathlib import Path
from typing import Any


def save_to_json(file_path: str | Path, data: list[dict[str, Any]]) -> None:
    """Сохраняет данные в JSON-файл.

    :param file_path: Путь к файлу.
    :param data: Данные для сохранения.
    """
    pass


def load_from_json(file_path: str | Path) -> list[dict[str, Any]]:
    """Загружает данные из JSON-файла.

    :param file_path: Путь к файлу.
    :return: Список словарей с данными.
    """
    pass
