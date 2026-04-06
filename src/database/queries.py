from tkinter.constants import INSERT

CREATE_TABLE_EMPLOYER = """
    CREATE TABLE IF NOT EXISTS employers (
        id INTEGER PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        url TEXT        
    );
"""
CREATE_TABLE_VACANCY = """
    CREATE TABLE IF NOT EXISTS vacancies (
        id INTEGER PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        url TEXT,
        employer_id INTEGER NOT NULL REFERENCES employers(id) ON DELETE CASCADE,
        salary_from INTEGER,     
        salary_to INTEGER,
        currency VARCHAR(5)                  
    );
"""

INSERT_EMPLOYER = """
    INSERT INTO employers
    VALUES (%s,%s,%s)
    ON CONFLICT DO NOTHING;
    
"""

INSERT_VACANCY = """
    INSERT INTO vacancies
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT DO NOTHING;
    
"""

GET_EMPLOYERS_VACANCY_COUNT = """
        SELECT employers.name,  COUNT(vacancies.id)
        FROM employers LEFT JOIN vacancies
        ON employers.id = vacancies.employer_id
        GROUP BY employers.name; 
"""
GET_ALL_VACANCIES = """
        SELECT v.id, e.name as employer,
               v.name, v.url, v.salary_from, v.salary_to, v.currency
        FROM vacancies v JOIN employers e
        ON v.employer_id = e.id
        ORDER BY e.name, v.name;
        """

GET_AVG_SALARY = """
        SELECT AVG(COALESCE(salary_from, salary_to)) 
        FROM vacancies 
        """

GET_HIGHER_SALARY = f"""
        SELECT e.name as employer,
               v.name, v.url, v.salary_from, v.salary_to, v.currency
        FROM vacancies v JOIN employers e
        ON v.employer_id = e.id
        WHERE COALESCE(salary_from, salary_to)>({GET_AVG_SALARY})
        ORDER BY  COALESCE(salary_from, salary_to) DESC, e.name, v.name;
       
"""
GET_VACANCY_BY_KEYWORD = """
        SELECT * FROM vacancies WHERE name ILIKE %s
"""
