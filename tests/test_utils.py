from typing import Any, TypeAlias
from unittest.mock import call, mock_open, patch

import pandas as pd
import pytest
from freezegun import freeze_time

from src import utils


DataFrameType: TypeAlias = pd.DataFrame


def test_excel_file_opener_file_not_found(wrong_path_to_file: str) -> None:
    with pytest.raises(FileNotFoundError):
        assert utils.excel_file_opener(wrong_path_to_file)


@patch("pandas.read_excel")
def test_excel_file_opener(mock_reader: Any) -> None:
    some_data_frame = pd.DataFrame({"numbers": ["1", "2", "3"], "letters": ["a", "b", "c"]})
    mock_reader.return_value = some_data_frame
    data = utils.excel_file_opener("path_to_some_file")

    assert list(data["numbers"]) == ["1", "2", "3"]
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
def test_format_date(date_string: str, expected: str) -> None:
    assert utils.format_date(date_string) == expected


@pytest.mark.parametrize("invalid_date_string", ["32.12.2025 00:00:00", "03-10-2020 13:05:23", "2020-10-03"])
def test_format_date_invalid_date(invalid_date_string: str) -> None:
    with pytest.raises(ValueError):
        assert utils.format_date(invalid_date_string)


@freeze_time("2000-01-01 01:00:00")
def test_greeting_by_time_night() -> None:
    assert utils.greeting_by_time() == "Доброй ночи!"


@freeze_time("2041-06-22 07:14:55")
def test_greeting_by_time_morning() -> None:
    assert utils.greeting_by_time() == "Доброе утро!"


@freeze_time("2025-12-04 13:44:55")
def test_greeting_by_time_day() -> None:
    assert utils.greeting_by_time() == "Добрый день!"


@freeze_time("2003-09-07 19:22:33")
def test_greeting_by_time_evening() -> None:
    assert utils.greeting_by_time() == "Добрый вечер!"


def test_filter_by_date(some_test_data: DataFrameType) -> None:
    assert utils.filter_by_date(some_test_data, "2017-10-10", "2023-01-01").to_dict(orient="list") == {
        "formated_date": ["2018-07-06", "2020-05-28"],
        "Дата операции": ["06.07.2018 14:29:32", "28.05.2020 19:44:22"],
        "Номер карты": ["*4321", "*1234"],
        "Сумма платежа": [-250.33, -555.11],
        "Валюта платежа": ["RUB", "RUB"],
        "Кэшбэк": [2, 5],
    }


def test_filter_by_date_invalid_data_type(invalid_data: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.filter_by_date(invalid_data, "2017-10-10", "2023-01-01")


def test_filter_by_date_no_key(data_invalid_keys: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.filter_by_date(data_invalid_keys, "2017-10-10", "2023-01-01")


def test_aggregate_by_card_number(some_test_data: DataFrameType) -> None:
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


def test_aggregate_by_card_number_invalid_data_type(invalid_data: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.aggregate_by_card_number(invalid_data)


def test_aggregate_by_card_number_no_key(data_invalid_keys: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.aggregate_by_card_number(data_invalid_keys)


def test_get_successful_transactions(status_test_data: DataFrameType) -> None:
    assert utils.get_successful_transactions(status_test_data).to_dict(orient="list") == {
        "Номер карты": ["*1234", "*4321", "*4321"],
        "Сумма платежа": [100, -250.33, 200],
        "Статус": ["OK", "OK", "OK"],
    }


def test_get_successful_transactions_invalid_data_type(invalid_data: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.get_successful_transactions(invalid_data)


def test_get_successful_transactions_no_key(data_invalid_keys: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.get_successful_transactions(data_invalid_keys)


def test_get_top_transactions_by_payment(top_transactions_data: DataFrameType) -> None:
    assert utils.get_top_transactions_by_payment(top_transactions_data) == [
        {
            "date": "11.10.2011",
            "amount": 10000,
            "currency": "RUB",
            "category": "Зарплата",
            "description": "ООО Бла-Бла",
        },
        {"date": "07.07.2010", "amount": -3333, "currency": "RUB", "category": "Лечение", "description": "Лекарства"},
        {
            "date": "28.05.2020",
            "amount": -555.11,
            "currency": "RUB",
            "category": "Развлечения",
            "description": "Театр",
        },
        {"date": "06.07.2018", "amount": -250.33, "currency": "RUB", "category": "Покупки", "description": "Покупка"},
        {"date": "23.10.2023", "amount": 200, "currency": "RUB", "category": "Развлечения", "description": "Лотерея"},
    ]


def test_get_top_transactions_by_payment_invalid_data_type(invalid_data: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.get_successful_transactions(invalid_data)


def test_get_top_transactions_by_payment_no_key(data_invalid_keys: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert utils.get_successful_transactions(data_invalid_keys)


mock_data = mock_open(
    read_data='{"Hello": ["Привет", "Здравствуйте", "Здарофф"], "Bye": ["Пока", "Прощай", "До свидания"]}'
)


@patch("builtins.open", mock_data)
def test_open_user_settings() -> None:
    assert utils.open_user_settings() == {
        "Hello": ["Привет", "Здравствуйте", "Здарофф"],
        "Bye": ["Пока", "Прощай", "До свидания"],
    }
    mock_data.assert_called_once_with("user_settings.json", "r", encoding="utf-8")


@patch("os.getenv")
@patch("requests.get")
def test_get_currency_rates(mock_get: Any, mock_env: Any) -> None:
    mock_env.return_value = "some_test_key"
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "source": "RUB",
        "quotes": {"RUBTRY": 0.5483, "RUBCNY": 0.0896, "RUBJPY": 2.0000},
    }
    required_rates = {
        "user_currencies": ["TRY", "CNY", "JPY"],
        "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
    }
    assert utils.get_currency_rates(required_rates) == [
        {"currency": "TRY", "rate": 1.82},
        {"currency": "CNY", "rate": 11.16},
        {"currency": "JPY", "rate": 0.5},
    ]
    mock_get.assert_called_once_with(
        "https://api.apilayer.com/currency_data/live?source=RUB&currencies=TRY,CNY,JPY",
        headers={"apikey": "some_test_key"},
    )
    mock_env.assert_called_once_with("exchangerates_API_KEY")


@patch("os.getenv")
@patch("requests.get")
def test_get_currency_rates_invalid_response(mock_get: Any, mock_env: Any) -> None:
    mock_env.return_value = "some_test_key"
    mock_get.return_value.status_code = 401
    required_rates = {
        "user_currencies": ["TRY", "CNY", "JPY"],
        "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
    }
    assert utils.get_currency_rates(required_rates) == []
    mock_get.assert_called_once_with(
        "https://api.apilayer.com/currency_data/live?source=RUB&currencies=TRY,CNY,JPY",
        headers={"apikey": "some_test_key"},
    )
    mock_env.assert_called_once_with("exchangerates_API_KEY")


@patch("os.getenv")
@patch("requests.get")
def test_get_stock_prices(mock_get: Any, mock_env: Any) -> None:
    mock_env.return_value = "some_test_key"
    mock_get.return_value.status_code = 200
    some_response_data = [
        {"symbol": "AAPL", "ask": 150.12, "bid": 149.12, "timestamp": 1767607137439},
        {"symbol": "AMZN", "ask": 3173.18, "bid": 3170.18, "timestamp": 1767607137439},
        {"symbol": "GOOGL", "ask": 2742.39, "bid": 2739.39, "timestamp": 1767607137439},
    ]
    mock_get.return_value.json.side_effect = some_response_data
    required_stocks = {"user_currencies": ["TRY", "CNY", "JPY"], "user_stocks": ["AAPL", "AMZN", "GOOGL"]}
    expected_calls = [
        call("https://api.finage.co.uk/last/stock/AAPL?apikey=some_test_key"),
        call().json(),
        call("https://api.finage.co.uk/last/stock/AMZN?apikey=some_test_key"),
        call().json(),
        call("https://api.finage.co.uk/last/stock/GOOGL?apikey=some_test_key"),
        call().json(),
    ]
    assert utils.get_stock_prices(required_stocks) == [
        {"stock": "AAPL", "price": 150.12},
        {"stock": "AMZN", "price": 3173.18},
        {"stock": "GOOGL", "price": 2742.39},
    ]
    mock_get.assert_has_calls(expected_calls, any_order=False)
    mock_env.assert_called_with("stockprices_API_KEY")


@patch("os.getenv")
@patch("requests.get")
def test_get_stock_prices_invalid_response(mock_invalid_get: Any, mock_invalid_env: Any) -> None:
    mock_invalid_env.return_value = "some_test_key"
    mock_invalid_get.return_value.status_code = 401
    some_required_stocks = {"user_currencies": ["TRY", "CNY", "JPY"], "user_stocks": ["AAPL", "AMZN", "GOOGL"]}
    expected_urls = [
        call("https://api.finage.co.uk/last/stock/AAPL?apikey=some_test_key"),
        call("https://api.finage.co.uk/last/stock/AMZN?apikey=some_test_key"),
        call("https://api.finage.co.uk/last/stock/GOOGL?apikey=some_test_key"),
    ]
    assert utils.get_stock_prices(some_required_stocks) == []
    mock_invalid_get.assert_has_calls(expected_urls, any_order=False)
    mock_invalid_env.assert_called_with("stockprices_API_KEY")
