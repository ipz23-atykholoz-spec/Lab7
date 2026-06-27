import csv
import random
from datetime import date
from pathlib import Path

from faker import Faker


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "data" / "employees.csv"
EMPLOYEE_COUNT = 500

HEADERS = [
    "Прізвище",
    "Ім'я",
    "По батькові",
    "Стать",
    "Дата народження",
    "Посада",
    "Місто проживання",
    "Адреса проживання",
    "Телефон",
    "Email",
]

MALE_PATRONYMICS = [
    "Олександрович",
    "Андрійович",
    "Богданович",
    "Васильович",
    "Вікторович",
    "Володимирович",
    "Григорович",
    "Дмитрович",
    "Євгенович",
    "Іванович",
    "Ігорович",
    "Костянтинович",
    "Максимович",
    "Миколайович",
    "Михайлович",
    "Олегович",
    "Павлович",
    "Петрович",
    "Романович",
    "Сергійович",
    "Степанович",
    "Юрійович",
]

FEMALE_PATRONYMICS = [
    "Олександрівна",
    "Андріївна",
    "Богданівна",
    "Василівна",
    "Вікторівна",
    "Володимирівна",
    "Григорівна",
    "Дмитрівна",
    "Євгенівна",
    "Іванівна",
    "Ігорівна",
    "Костянтинівна",
    "Максимівна",
    "Миколаївна",
    "Михайлівна",
    "Олегівна",
    "Павлівна",
    "Петрівна",
    "Романівна",
    "Сергіївна",
    "Степанівна",
    "Юріївна",
]


def employee_name(fake: Faker, gender: str) -> tuple[str, str, str]:
    if gender == "Чоловіча":
        return (
            fake.last_name_male(),
            fake.first_name_male(),
            random.choice(MALE_PATRONYMICS),
        )

    return (
        fake.last_name_female(),
        fake.first_name_female(),
        random.choice(FEMALE_PATRONYMICS),
    )


def generate_employee(fake: Faker, gender: str) -> dict[str, str]:
    last_name, first_name, patronymic = employee_name(fake, gender)
    birth_date = fake.date_between_dates(
        date_start=date(1946, 1, 1),
        date_end=date(2011, 12, 31),
    )

    return {
        "Прізвище": last_name,
        "Ім'я": first_name,
        "По батькові": patronymic,
        "Стать": gender,
        "Дата народження": birth_date.isoformat(),
        "Посада": fake.job(),
        "Місто проживання": fake.city(),
        "Адреса проживання": fake.address().replace("\n", ", "),
        "Телефон": fake.phone_number(),
        "Email": fake.unique.email(),
    }


def create_csv() -> None:
    fake = Faker(locale="uk_UA")
    Faker.seed(random.randint(1, 1_000_000))

    genders = ["Чоловіча"] * 300 + ["Жіноча"] * 200
    random.shuffle(genders)

    employees = [generate_employee(fake, gender) for gender in genders]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(employees)


if __name__ == "__main__":
    create_csv()
    print("CSV файл створено")