import pytest
from freezegun import freeze_time

from src import utils
from unittest.mock import patch
import pandas as pd


def test_utils_logger_decorator():
    @utils.utils_logger_decorator
    def some_func(name):
        return list(name)

    assert some_func("Иван") == ["И", "в", "а", "н"]


def test_utils_logger_decorator_error():
    @utils.utils_logger_decorator
    def error_func():
        raise TypeError

    assert error_func() == ""


def test_excel_file_opener_file_not_found(wrong_path_to_file):
    with pytest.raises(FileNotFoundError):
        assert utils.excel_file_opener(wrong_path_to_file)


@patch("pandas.read_excel")
def test_excel_file_opener(mock_reader):
    some_data_frame = pd.DataFrame({"numbers": ["1", "2", "3"], "letters": ["a", "b", "c"]})
    mock_reader.return_value = some_data_frame
    data = utils.excel_file_opener("path_to_some_file")

    assert list(data.loc[:, "numbers"]) == ["1", "2", "3"]
    assert list(data.columns) == ["numbers", "letters"]
    mock_reader.assert_called_once_with("path_to_some_file")


@pytest.mark.parametrize(
    "date_string, expected",
    [
        ("30.12.2021 19:18:22", "2021-12-30"),
        ("03.10.2020 13:05:23", "2020-10-03"),
        ("16.11.2120 00:01:02", "2120-11-16"),
        ("31.03.1888 12:12:12", "1888-03-31"),
    ],
)
def test_format_date(date_string, expected):
    assert utils.format_date(date_string) == expected


@pytest.mark.parametrize("invalid_date_string", ["32.12.2025 00:00:00", "03-10-2020 13:05:23", "2020-10-03"])
def test_format_date_invalid_date(invalid_date_string):
    with pytest.raises(ValueError):
        assert utils.format_date(invalid_date_string)


@freeze_time("2000-01-01 01:00:00")
def test_greeting_by_time_night():
    assert utils.greeting_by_time() == "Доброй ночи!"


@freeze_time("2041-06-22 07:14:55")
def test_greeting_by_time_morning():
    assert utils.greeting_by_time() == "Доброе утро!"


@freeze_time("2025-12-04 13:44:55")
def test_greeting_by_time_day():
    assert utils.greeting_by_time() == "Добрый день!"


@freeze_time("2003-09-07 19:22:33")
def test_greeting_by_time_evening():
    assert utils.greeting_by_time() == "Добрый вечер!"


def test_filter_by_date(some_test_data):
    assert utils.filter_by_date(some_test_data, "2017-10-10", "2023-01-01").to_dict(orient="list") == {
        "formated_date": ["2018-07-06", "2020-05-28"],
        "Дата операции": ["06.07.2018 14:29:32", "28.05.2020 19:44:22"],
        "Номер карты": ["*4321", "*1234"],
        "Сумма платежа": [-250.33, -555.11],
        "Валюта платежа": ["RUB", "RUB"],
        "Кэшбэк": [2, 5],
    }


def test_filter_by_date_invalid_data_type(invalid_data):
    with pytest.raises(TypeError):
        assert utils.filter_by_date(invalid_data, "2017-10-10", "2023-01-01")


def test_filter_by_date_no_key(data_invalid_keys):
    with pytest.raises(KeyError):
        assert utils.filter_by_date(data_invalid_keys, "2017-10-10", "2023-01-01")


def test_aggregate_by_card_number(some_test_data):
    assert utils.aggregate_by_card_number(some_test_data) == [
        {"last_digits": "*1234", "currencies": {"RUB": {"total_spent": -455.11, "cashback": 5.0}}},
        {
            "last_digits": "*4321",
            "currencies": {
                "RUB": {"total_spent": -250.33, "cashback": 2.0},
                "USD": {"total_spent": 200, "cashback": 0.0},
            },
        },
    ]


def test_aggregate_by_card_number_invalid_data_type(invalid_data):
    with pytest.raises(AttributeError):
        assert utils.aggregate_by_card_number(invalid_data)


def test_aggregate_by_card_number_no_key(data_invalid_keys):
    with pytest.raises(KeyError):
        assert utils.aggregate_by_card_number(data_invalid_keys)
