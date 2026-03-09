# HH.ru vacancies database project

Учебный проект для получения данных о работодателях и вакансиях с hh.ru,
сохранения их в PostgreSQL и дальнейшей работы с данными через класс DBManager.

## Стек
- Python
- requests
- psycopg2
- python-dotenv
- PostgreSQL

## Структура
- `src/api` — работа с API hh.ru
- `src/database` — работа с PostgreSQL
- `src/services` — логика сбора и подготовки вакансий
- `src/utils` — вспомогательные модули и работа с файлами
- `src/cli` — пользовательский интерфейс
- `main.py` — точка входа

## Запуск
1. Создайте БД PostgreSQL.
2. Скопируйте `.env.sample` в `.env`.
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Запустите проект:
   ```bash
   python main.py
   ```
