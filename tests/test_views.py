import json
from typing import Any, TypeAlias
from unittest.mock import patch

import pandas as pd
from freezegun import freeze_time

from src import views


DataFrameType: TypeAlias = pd.DataFrame


def test_views_logger_decorator() -> None:
    @views.views_logger_decorator
    def some_func(name: str) -> list:
        return list(name)

    assert some_func("Иван") == ["И", "в", "а", "н"]


def test_views_logger_decorator_error() -> None:
    @views.views_logger_decorator
    def error_func() -> None:
        raise TypeError

    assert error_func() == "Ошибка обработки"


@freeze_time("2020-01-23 23:55:00")
@patch("src.utils.open_user_settings")
@patch("src.utils.excel_file_opener")
@patch("src.utils.get_currency_rates")
@patch("src.utils.get_stock_prices")
def test_main_page(mock_stocks: Any, mock_currencies: Any, mock_excel: Any, mock_settings: Any) -> None:
    mock_settings.return_value = {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN"]}
    test_data = pd.DataFrame(
        {
            "Дата операции": [
                "22.02.2019 10:25:51",
                "04.01.2020 13:33:11",
                "06.01.2020 13:51:25",
                "08.01.2020 15:04:18",
                "11.01.2020 13:10:54",
                "12.01.2020 11:50:11",
                "15.01.2020 15:04:18",
                "18.01.2020 12:26:09",
                "20.01.2020 15:04:18",
                "23.01.2020 13:10:54",
            ],
            "Номер карты": ["*1234", "*1234", "*3456", "*1234", "*3456", "*6789", "*6789", "*1234", "*6789", "*6789"],
            "Статус": ["OK", "OK", "OK", "OK", "OK", "FAILED", "OK", "OK", "FAILED", "OK"],
            "Сумма платежа": [1000, -2000, 3000, -4444, 555.55, -606.06, 7000, 8800.88, -99, 1111],
            "Валюта платежа": ["RUB", "RUB", "RUB", "RUB", "RUB", "USD", "RUB", "RUB", "USD", "USD"],
            "Кэшбэк": [None, 20, None, 44, None, None, None, None, None, None],
            "Категория": [
                "Внесение наличных",
                "Билеты",
                "Переводы",
                "Покупки",
                "Пенсия",
                "Билеты",
                "Переводы",
                "Переводы",
                "Покупки",
                "Переводы",
            ],
            "Описание": [
                "Пополнение",
                "Поездка в санаторий",
                "Перевод",
                "Покупка продуктов",
                "Пенсия за прошлый месяц",
                "Поездка на курорт",
                "Перевод",
                "Подарок от родственников",
                "Онлайн-покупка",
                "Подарок от родственников",
            ],
            "Сумма операции с округлением": [1000, 2000, 3000, 4444, 555.55, -606.06, 7000, 8800.88, 99, 1111],
        }
    )
    mock_excel.return_value = test_data
    mock_currencies.return_value = [{"currency": "USD", "rate": 80.11}, {"currency": "EUR", "rate": 94.22}]
    mock_stocks.return_value = [{"stock": "AAPL", "price": 1111.11}, {"stock": "AMZN", "price": 2222.22}]

    result = {
        "greeting": "Доброй ночи!",
        "cards": [
            {"last_digits": "*1234", "currencies": {"RUB": {"total_spent": 2356.88, "cashback": 64.0}}},
            {"last_digits": "*3456", "currencies": {"RUB": {"total_spent": 3555.55, "cashback": 0.0}}},
            {
                "last_digits": "*6789",
                "currencies": {
                    "RUB": {"total_spent": 7000.0, "cashback": 0.0},
                    "USD": {"total_spent": 1111.0, "cashback": 0.0},
                },
            },
        ],
        "top_transactions": [
            {
                "date": "18.01.2020",
                "amount": 8800.88,
                "currency": "RUB",
                "category": "Переводы",
                "description": "Подарок от родственников",
            },
            {
                "date": "15.01.2020",
                "amount": 7000.0,
                "currency": "RUB",
                "category": "Переводы",
                "description": "Перевод",
            },
            {
                "date": "08.01.2020",
                "amount": -4444.0,
                "currency": "RUB",
                "category": "Покупки",
                "description": "Покупка продуктов",
            },
            {
                "date": "06.01.2020",
                "amount": 3000.0,
                "currency": "RUB",
                "category": "Переводы",
                "description": "Перевод",
            },
            {
                "date": "04.01.2020",
                "amount": -2000.0,
                "currency": "RUB",
                "category": "Билеты",
                "description": "Поездка в санаторий",
            },
        ],
        "currency_rates": [{"currency": "USD", "rate": 80.11}, {"currency": "EUR", "rate": 94.22}],
        "stock_prices": [{"stock": "AAPL", "price": 1111.11}, {"stock": "AMZN", "price": 2222.22}],
    }

    assert views.main_page("2020-01-23 23:55:00") == json.dumps(result, indent=4, ensure_ascii=False)
    mock_stocks.assert_called_once_with({"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN"]})
    mock_currencies.assert_called_once_with({"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN"]})
    mock_excel.assert_called_once_with("data/operations.xlsx")
    mock_settings.assert_called_once()
