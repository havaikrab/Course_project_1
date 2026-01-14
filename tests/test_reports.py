import json
from typing import TypeAlias

import pandas as pd
import pytest
from freezegun import freeze_time

from src import reports


DataFrameType: TypeAlias = pd.DataFrame


def test_reports_logger_decorator() -> None:
    @reports.reports_logger_decorator
    def some_func(name: str) -> list:
        return list(name)

    assert some_func("Иван") == ["И", "в", "а", "н"]


def test_reports_logger_decorator_error() -> None:
    @reports.reports_logger_decorator
    def error_func() -> None:
        raise TypeError

    assert error_func() == "Ошибка обработки"


def test_write_to_file_default_filename() -> None:
    @reports.write_to_file()
    def greeting() -> str:
        return json.dumps({"Привет": "Hello"})

    assert greeting() == json.dumps({"Привет": "Hello"})
    with open("reports/reports.json", "r", encoding="utf-8") as file:
        result = file.read()
    assert result == json.dumps({"Привет": "Hello"})


def test_write_to_file_error(data_invalid_keys: DataFrameType) -> None:
    @reports.write_to_file()
    def filter_by_card_number(data_base: DataFrameType) -> DataFrameType:
        filtered_data = data_base.loc[data_base["Номер карты"] == "*1234"]
        return filtered_data

    assert filter_by_card_number(data_invalid_keys) == '"Ошибка обработки"'


def test_write_to_file_user_filename(some_test_data: DataFrameType) -> None:
    @reports.write_to_file("test_report.txt")
    def greeting() -> str:
        return json.dumps({"Привет": "Hello"})

    assert greeting() == json.dumps({"Привет": "Hello"})
    with open("test_report.txt", "r", encoding="utf-8") as file:
        result = file.read()
    assert result == json.dumps({"Привет": "Hello"})


@freeze_time("2000-05-29 11:11:11")
@pytest.mark.parametrize(
    "data_base, category, date, expected",
    [
        (
            pd.DataFrame(
                {
                    "Дата операции": [
                        "29.01.2019 01:02:03",
                        "31.01.2019 04:05:06",
                        "16.02.2019 07:08:09",
                        "31.03.2019 10:11:12",
                        "31.05.2019 13:14:15",
                    ],
                    "Категория": ["Покупки", "Покупки", "Зарплата", "Покупки", "Покупки"],
                    "Сумма платежа": [100, 200, 300, 400, 500],
                    "Валюта платежа": ["RUB", "RUB", "RUB", "USD", "RUB"],
                    "Описание": ["DNS", "Магнит", "ООО Бла-Бла", "Ali-Express", "Пятерочка"],
                    "Статус": ["OK", "OK", "FAILED", "OK", "OK"],
                    "Номер карты": ["*1234", "*1234", "*1234", "*4321", "*1234"],
                }
            ),
            "покупки",
            "2019-05-31",
            {
                "category": "покупки",
                "currency_spent": {
                    "USD": {
                        "total_spent": 400.0,
                        "operations": [
                            {
                                "Дата операции": "31.03.2019 10:11:12",
                                "Номер карты": "*4321",
                                "Сумма платежа": 400,
                                "Описание": "Ali-Express",
                            }
                        ],
                    },
                    "RUB": {
                        "total_spent": 500.0,
                        "operations": [
                            {
                                "Дата операции": "31.05.2019 13:14:15",
                                "Номер карты": "*1234",
                                "Сумма платежа": 500,
                                "Описание": "Пятерочка",
                            }
                        ],
                    },
                },
            },
        ),
        (
            pd.DataFrame(
                {
                    "Дата операции": [
                        "31.10.2017 01:02:03",
                        "16.11.2017 04:05:06",
                        "10.12.2017 07:08:09",
                        "31.03.2019 10:11:12",
                        "31.05.2019 13:14:15",
                    ],
                    "Категория": ["Покупки", "Покупки", "Зарплата", "Покупки", "Покупки"],
                    "Сумма платежа": [100, 200, 300, 400, 500],
                    "Валюта платежа": ["RUB", "RUB", "RUB", "USD", "RUB"],
                    "Описание": ["DNS", "Магнит", "ООО Бла-Бла", "Ali-Express", "Пятерочка"],
                    "Статус": ["OK", "OK", "FAILED", "OK", "OK"],
                    "Номер карты": ["*1234", "*1234", "*1234", "*4321", "*1234"],
                }
            ),
            "покупки",
            "2018-01-31",
            {
                "category": "покупки",
                "currency_spent": {
                    "RUB": {
                        "total_spent": 300.0,
                        "operations": [
                            {
                                "Дата операции": "31.10.2017 01:02:03",
                                "Номер карты": "*1234",
                                "Сумма платежа": 100,
                                "Описание": "DNS",
                            },
                            {
                                "Дата операции": "16.11.2017 04:05:06",
                                "Номер карты": "*1234",
                                "Сумма платежа": 200,
                                "Описание": "Магнит",
                            },
                        ],
                    }
                },
            },
        ),
        (
            pd.DataFrame(
                {
                    "Дата операции": [
                        "30.04.2016 01:02:03",
                        "31.05.2016 04:05:06",
                        "10.06.2016 07:08:09",
                        "31.07.2016 10:11:12",
                        "31.08.2016 13:14:15",
                    ],
                    "Категория": ["Покупки", "Покупки", "Зарплата", "Покупки", "Покупки"],
                    "Сумма платежа": [100, 200, 300, 400, 500],
                    "Валюта платежа": ["RUB", "RUB", "RUB", "USD", "RUB"],
                    "Описание": ["DNS", "Магнит", "ООО Бла-Бла", "Ali-Express", "Пятерочка"],
                    "Статус": ["OK", "OK", "FAILED", "OK", "OK"],
                    "Номер карты": ["*1234", "*1234", "*1234", "*4321", "*1234"],
                }
            ),
            "покупки",
            "2016-07-31",
            {
                "category": "покупки",
                "currency_spent": {
                    "RUB": {
                        "total_spent": 200.0,
                        "operations": [
                            {
                                "Дата операции": "31.05.2016 04:05:06",
                                "Номер карты": "*1234",
                                "Сумма платежа": 200,
                                "Описание": "Магнит",
                            }
                        ],
                    },
                    "USD": {
                        "total_spent": 400.0,
                        "operations": [
                            {
                                "Дата операции": "31.07.2016 10:11:12",
                                "Номер карты": "*4321",
                                "Сумма платежа": 400,
                                "Описание": "Ali-Express",
                            }
                        ],
                    },
                },
            },
        ),
        (
            pd.DataFrame(
                {
                    "Дата операции": [
                        "15.01.2016 01:02:03",
                        "29.02.2016 04:05:06",
                        "12.03.2016 07:08:09",
                        "15.04.2016 10:11:12",
                        "31.08.2016 13:14:15",
                    ],
                    "Категория": ["Покупки", "Покупки", "Зарплата", "Покупки", "Покупки"],
                    "Сумма платежа": [100, 200, 300, 400, 500],
                    "Валюта платежа": ["RUB", "RUB", "RUB", "USD", "RUB"],
                    "Описание": ["DNS", "Магнит", "ООО Бла-Бла", "Ali-Express", "Пятерочка"],
                    "Статус": ["OK", "OK", "FAILED", "OK", "OK"],
                    "Номер карты": ["*1234", "*1234", "*1234", "*4321", "*1234"],
                }
            ),
            "покупки",
            "2016-04-15",
            {
                "category": "покупки",
                "currency_spent": {
                    "RUB": {
                        "total_spent": 300.0,
                        "operations": [
                            {
                                "Дата операции": "15.01.2016 01:02:03",
                                "Номер карты": "*1234",
                                "Сумма платежа": 100,
                                "Описание": "DNS",
                            },
                            {
                                "Дата операции": "29.02.2016 04:05:06",
                                "Номер карты": "*1234",
                                "Сумма платежа": 200,
                                "Описание": "Магнит",
                            },
                        ],
                    },
                    "USD": {
                        "total_spent": 400.0,
                        "operations": [
                            {
                                "Дата операции": "15.04.2016 10:11:12",
                                "Номер карты": "*4321",
                                "Сумма платежа": 400,
                                "Описание": "Ali-Express",
                            }
                        ],
                    },
                },
            },
        ),
        (
            pd.DataFrame(
                {
                    "Дата операции": [
                        "29.01.2000 01:02:03",
                        "29.02.2000 04:05:06",
                        "16.03.2000 07:08:09",
                        "30.04.2000 10:11:12",
                        "29.05.2000 13:14:15",
                    ],
                    "Категория": ["Покупки", "Покупки", "Зарплата", "Покупки", "Покупки"],
                    "Сумма платежа": [100, 200, 300, 400, 500],
                    "Валюта платежа": ["RUB", "RUB", "RUB", "USD", "RUB"],
                    "Описание": ["DNS", "Магнит", "ООО Бла-Бла", "Ali-Express", "Пятерочка"],
                    "Статус": ["OK", "OK", "FAILED", "OK", "OK"],
                    "Номер карты": ["*1234", "*1234", "*1234", "*4321", "*1234"],
                }
            ),
            "покупки",
            None,
            {
                "category": "покупки",
                "currency_spent": {
                    "RUB": {
                        "total_spent": 700.0,
                        "operations": [
                            {
                                "Дата операции": "29.02.2000 04:05:06",
                                "Номер карты": "*1234",
                                "Сумма платежа": 200,
                                "Описание": "Магнит",
                            },
                            {
                                "Дата операции": "29.05.2000 13:14:15",
                                "Номер карты": "*1234",
                                "Сумма платежа": 500,
                                "Описание": "Пятерочка",
                            },
                        ],
                    },
                    "USD": {
                        "total_spent": 400.0,
                        "operations": [
                            {
                                "Дата операции": "30.04.2000 10:11:12",
                                "Номер карты": "*4321",
                                "Сумма платежа": 400,
                                "Описание": "Ali-Express",
                            }
                        ],
                    },
                },
            },
        ),
    ],
)
def test_spending_by_category(data_base: DataFrameType, category: str, date: str, expected: dict) -> None:
    assert reports.spending_by_category(data_base, category, date) == json.dumps(
        expected, indent=4, ensure_ascii=False
    )
