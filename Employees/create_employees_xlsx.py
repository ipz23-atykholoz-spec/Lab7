from datetime import date
from pathlib import Path
import sys

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "data" / "employees.csv"
XLSX_FILE = BASE_DIR / "data" / "employees.xlsx"

AGE_SHEETS = {
    "younger_18": lambda age: age < 18,
    "18-45": lambda age: 18 <= age <= 45,
    "45-70": lambda age: 45 < age <= 70,
    "older_70": lambda age: age > 70,
}


def calculate_age(birth_date: pd.Timestamp) -> int:
    today = date.today()
    born = birth_date.date()
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def read_employees() -> pd.DataFrame:
    employees = pd.read_csv(CSV_FILE, encoding="utf-8-sig")
    employees["Дата народження"] = pd.to_datetime(
        employees["Дата народження"],
        format="%Y-%m-%d",
        errors="raise",
    )
    employees["Вік"] = employees["Дата народження"].apply(calculate_age)
    employees["Дата народження"] = employees["Дата народження"].dt.strftime("%Y-%m-%d")
    return employees


def employee_age_table(employees: pd.DataFrame) -> pd.DataFrame:
    columns = ["Прізвище", "Ім'я", "По батькові", "Дата народження", "Вік"]
    table = employees.loc[:, columns].copy()
    table.insert(0, "№", range(1, len(table) + 1))
    return table


def create_xlsx() -> None:
    try:
        employees = read_employees()
    except (FileNotFoundError, PermissionError, pd.errors.EmptyDataError, pd.errors.ParserError, ValueError) as error:
        print(f"Помилка: відсутній CSV файл або виникла проблема при відкритті CSV: {error}")
        sys.exit(1)

    try:
        XLSX_FILE.parent.mkdir(parents=True, exist_ok=True)
        with pd.ExcelWriter(XLSX_FILE, engine="openpyxl") as writer:
            employees.drop(columns=["Вік"]).to_excel(writer, sheet_name="all", index=False)

            for sheet_name, condition in AGE_SHEETS.items():
                filtered = employees[employees["Вік"].apply(condition)]
                employee_age_table(filtered).to_excel(writer, sheet_name=sheet_name, index=False)
    except (OSError, PermissionError, ValueError) as error:
        print(f"Помилка: неможливо створити XLSX файл: {error}")
        sys.exit(1)

    print("Ok")


if __name__ == "__main__":
    create_xlsx()