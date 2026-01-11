from typing import TypeAlias

import numpy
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


def test_write_to_file_default_filename(some_test_data: DataFrameType) -> None:
    @reports.write_to_file()
    def filter_by_card_number(data_base: DataFrameType) -> DataFrameType:
        filtered_data = data_base.loc[data_base["Номер карты"] == "*1234"]
        return filtered_data

    expected_data = pd.DataFrame(
        {
            "Дата операции": ["30.12.2015 19:18:22", "28.05.2020 19:44:22"],
            "Номер карты": ["*1234", "*1234"],
            "Сумма платежа": [100, -555.11],
            "Валюта платежа": ["RUB", "RUB"],
            "Кэшбэк": [numpy.nan, 5],
        }
    )
    result_data = filter_by_card_number(some_test_data)

    assert result_data.reset_index(drop=True).equals(expected_data.reset_index(drop=True))


def test_write_to_file_error(data_invalid_keys: DataFrameType) -> None:
    @reports.write_to_file()
    def filter_by_card_number(data_base: DataFrameType) -> DataFrameType:
        filtered_data = data_base.loc[data_base["Номер карты"] == "*1234"]
        return filtered_data

    assert filter_by_card_number(data_invalid_keys) == "Ошибка обработки"


def test_write_to_file_user_filename(some_test_data: DataFrameType) -> None:
    @reports.write_to_file("test_report.csv")
    def filter_by_card_number(data_base: DataFrameType) -> DataFrameType:
        filtered_data = data_base.loc[data_base["Номер карты"] == "*1234"]
        return filtered_data

    expected_data = pd.DataFrame(
        {
            "Дата операции": ["30.12.2015 19:18:22", "28.05.2020 19:44:22"],
            "Номер карты": ["*1234", "*1234"],
            "Сумма платежа": [100, -555.11],
            "Валюта платежа": ["RUB", "RUB"],
            "Кэшбэк": [numpy.nan, 5],
        }
    )
    result_data = filter_by_card_number(some_test_data)
    with open("test_report.csv", "r", encoding="utf-8") as file:
        written_data = file.read()
        last_record = written_data.split("\n")[-4:]

    assert result_data.reset_index(drop=True).equals(expected_data.reset_index(drop=True))
    assert last_record == [
        "Дата операции,Номер карты,Сумма платежа,Валюта платежа,Кэшбэк",
        "30.12.2015 19:18:22,*1234,100.0,RUB,nan",
        "28.05.2020 19:44:22,*1234,-555.11,RUB,5.0",
        "",
    ]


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
                    "Сумма": [100, 200, 300, 400, 500],
                }
            ),
            "Покупки",
            "2019-05-31",
            {
                "Дата операции": ["31.03.2019 10:11:12", "31.05.2019 13:14:15"],
                "Категория": ["Покупки", "Покупки"],
                "Сумма": [400, 500],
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
                    "Сумма": [100, 200, 300, 400, 500],
                }
            ),
            "Покупки",
            "2018-01-31",
            {
                "Дата операции": ["31.10.2017 01:02:03", "16.11.2017 04:05:06"],
                "Категория": ["Покупки", "Покупки"],
                "Сумма": [100, 200],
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
                    "Сумма": [100, 200, 300, 400, 500],
                }
            ),
            "Покупки",
            "2016-07-31",
            {
                "Дата операции": ["31.05.2016 04:05:06", "31.07.2016 10:11:12"],
                "Категория": ["Покупки", "Покупки"],
                "Сумма": [200, 400],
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
                    "Сумма": [100, 200, 300, 400, 500],
                }
            ),
            "Покупки",
            "2016-04-15",
            {
                "Дата операции": ["15.01.2016 01:02:03", "29.02.2016 04:05:06", "15.04.2016 10:11:12"],
                "Категория": ["Покупки", "Покупки", "Покупки"],
                "Сумма": [100, 200, 400],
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
                    "Сумма": [100, 200, 300, 400, 500],
                }
            ),
            "Покупки",
            None,
            {
                "Дата операции": ["29.02.2000 04:05:06", "30.04.2000 10:11:12", "29.05.2000 13:14:15"],
                "Категория": ["Покупки", "Покупки", "Покупки"],
                "Сумма": [200, 400, 500],
            },
        ),
    ],
)
def test_spending_by_category(data_base: DataFrameType, category: str, date: str, expected: dict) -> None:
    assert (
        reports.spending_by_category(data_base, category, date)
        .reset_index(drop=True)
        .equals(pd.DataFrame(expected).reset_index(drop=True))
    )
