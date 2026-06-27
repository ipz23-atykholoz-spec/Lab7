from datetime import date
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "data" / "employees.csv"
CHARTS_DIR = BASE_DIR / "charts"

AGE_CATEGORIES = {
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
    employees["Вікова категорія"] = employees["Вік"].apply(get_age_category)
    return employees


def get_age_category(age: int) -> str:
    for category, condition in AGE_CATEGORIES.items():
        if condition(age):
            return category
    return "unknown"


def save_bar_chart(series: pd.Series, title: str, file_name: str) -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    ax = series.plot(kind="bar", color=["#2f80ed", "#eb5757", "#27ae60", "#f2994a"])
    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylabel("Кількість")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / file_name)
    plt.close()


def print_series(title: str, series: pd.Series) -> None:
    print(title)
    for name, count in series.items():
        print(f"{name}: {count}")
    print()


def analyze() -> None:
    try:
        employees = read_employees()
    except (FileNotFoundError, PermissionError, pd.errors.EmptyDataError, pd.errors.ParserError, ValueError) as error:
        print(f"Помилка: відсутній CSV файл або виникла проблема при відкритті CSV: {error}")
        sys.exit(1)

    print("Ok")

    gender_counts = employees["Стать"].value_counts().reindex(["Чоловіча", "Жіноча"], fill_value=0)
    print_series("Кількість співробітників за статтю:", gender_counts)
    save_bar_chart(gender_counts, "Співробітники за статтю", "gender_counts.png")

    age_counts = employees["Вікова категорія"].value_counts().reindex(AGE_CATEGORIES.keys(), fill_value=0)
    print_series("Кількість співробітників за віковими категоріями:", age_counts)
    save_bar_chart(age_counts, "Співробітники за віковими категоріями", "age_category_counts.png")

    for category in AGE_CATEGORIES:
        category_data = employees[employees["Вікова категорія"] == category]
        category_gender_counts = category_data["Стать"].value_counts().reindex(["Чоловіча", "Жіноча"], fill_value=0)
        print_series(f"Стать у категорії {category}:", category_gender_counts)
        save_bar_chart(
            category_gender_counts,
            f"Стать у категорії {category}",
            f"{category}_gender_counts.png",
        )


if __name__ == "__main__":
    analyze()