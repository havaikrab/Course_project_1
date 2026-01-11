import datetime
import json
import logging
import os
from typing import Dict, TypeAlias

import pandas as pd
import requests
from dotenv import load_dotenv


DataFrameType: TypeAlias = pd.DataFrame

utils_logger = logging.getLogger("utils_logger")
os.makedirs("logs/", exist_ok=True)
utils_handler = logging.FileHandler("logs/utils_logs.log", mode="w", encoding="utf-8")
utils_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
utils_handler.setFormatter(utils_formatter)
utils_logger.addHandler(utils_handler)
utils_logger.setLevel(logging.WARNING)


def excel_file_opener(path_to_file: str) -> DataFrameType:
    """Принимает строку, содержащую путь к открываемому excel-файлу, возвращает объект DataFrame."""

    operations_data = pd.read_excel(path_to_file)
    return operations_data


def format_date(date_string: str) -> str:
    """Преобразует формат строки даты из 'dd.mm.YYYY HH:MM:SS' в 'YYYY-mm-dd'"""

    date_obj = datetime.datetime.strptime(date_string, "%d.%m.%Y %H:%M:%S")
    new_date = date_obj.strftime("%Y-%m-%d")
    return new_date


def greeting_by_time() -> str:
    """Возвращает строку приветствия в зависимости от времени суток, например, 'Добрый день!'"""

    time_now = datetime.datetime.now()
    if 5 <= int(time_now.hour) < 11:
        greeting = "Доброе утро!"
    elif 11 <= int(time_now.hour) < 17:
        greeting = "Добрый день!"
    elif 17 <= int(time_now.hour) < 23:
        greeting = "Добрый вечер!"
    else:
        greeting = "Доброй ночи!"
    return greeting


def filter_by_date(data_base: DataFrameType, start_period: str, end_period: str) -> DataFrameType:
    """Принимает объект DataFrame и две строки, соответствующие начальной дате и конечной дате периода.
    Возвращает объект DataFrame с данными соответствующими переданному периоду."""

    data_base["formated_date"] = data_base["Дата операции"].apply(format_date)
    filtered_by_date_data = data_base.loc[
        (data_base["formated_date"] >= start_period) & (data_base["formated_date"] <= end_period)
    ]
    return filtered_by_date_data


def aggregate_by_card_number(data_base: DataFrameType) -> list:
    """Принимает объект DataFrame, возвращает список словарей, соответствующих каждому номеру карты,
    и содержащих следующую информацию: последние 4 цифры карты, валюту карты, суммарные расходы, кешбэк"""

    data_base = data_base.loc[data_base["Номер карты"].notnull()]
    card_numbers = list(data_base["Номер карты"].unique())
    result_list = list()
    for number in card_numbers:
        data_by_card = data_base[data_base["Номер карты"] == number]
        card_dict = {"last_digits": number, "currencies": {}}
        currencies_by_card = list(data_by_card["Валюта платежа"].unique())
        for currency in currencies_by_card:
            card_dict["currencies"][currency] = {}
            data_by_card_currency = data_by_card.loc[data_by_card["Валюта платежа"] == currency]
            total_spent = data_by_card_currency["Сумма платежа"].sum()
            cashback = data_by_card_currency["Кэшбэк"].sum()
            card_dict["currencies"][currency]["total_spent"] = round(float(total_spent), 2)
            card_dict["currencies"][currency]["cashback"] = round(float(cashback), 2)
        result_list.append(card_dict)
    return result_list


def get_successful_transactions(data_base: DataFrameType) -> DataFrameType:
    """Принимает объект DataFrame, содержащий информацию о банковских транзакциях,
    возвращает объект DataFrame, содержащий только транзакции со статусом 'ОК'"""

    data_base = data_base[data_base["Статус"] == "OK"]
    return data_base


def get_top_transactions_by_payment(data_base: DataFrameType) -> list:
    """Принимает объект DataFrame, возвращает список словарей 5ти транзакций с максимальной суммой платежа,
    содержащих следующую информацию: дату, сумму, категорию, описание операции"""

    sorted_data = data_base.sort_values("Сумма операции с округлением", ascending=False).head()
    sorted_data = sorted_data.loc[:, ["Дата операции", "Сумма платежа", "Валюта платежа", "Категория", "Описание"]]
    sorted_data.rename(
        columns={
            "Дата операции": "date",
            "Сумма платежа": "amount",
            "Валюта платежа": "currency",
            "Категория": "category",
            "Описание": "description",
        },
        inplace=True,
    )
    sorted_data["date"] = sorted_data["date"].map(lambda x: x[:10])
    result = list(sorted_data.to_dict(orient="index").values())
    return result


def open_user_settings() -> dict:
    """Возвращает словарь со списками кодов валют и акций,
    актуальных для пользователя, из файла user_settings.json"""

    with open("user_settings.json", "r", encoding="utf-8") as file:
        result = dict(json.load(file))
        return result


def get_currency_rates(requirements_dict: Dict[str, list]) -> list:
    """Принимает словарь, содержащий список кодов валют,
    совершает запрос курса каждой из указанных валют по отношению к рублю,
    возвращает список словарей с курсами указанных валют"""

    required_currencies_list: list[str] = requirements_dict.get("user_currencies", [])
    required_currencies: str = ",".join(required_currencies_list)
    load_dotenv()
    api_key = os.getenv("exchangerates_API_KEY")
    headers = {"apikey": api_key}
    url = f"https://api.apilayer.com/currency_data/live?source=RUB&currencies={required_currencies}"
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        rates_data = response.json()
        report_list = list()
        for key, value in rates_data.get("quotes").items():
            currency_dict = dict.fromkeys(["currency", "rate"])
            currency_dict["currency"] = key[3:]
            currency_dict["rate"] = round(1 / value, 2)
            report_list.append(currency_dict)
        return report_list
    else:
        utils_logger.warning(f"Неудачная попытка запроса курса валюты, статус запроса {response.status_code}")
        return []


def get_stock_prices(requirements_dict: dict) -> list:
    """Принимает словарь, содержащий список кодов валют,
    совершает запрос курса каждой из указанных валют по отношению к рублю,
    возвращает список словарей с курсами указанных валют"""

    required_stocks = requirements_dict.get("user_stocks", [])
    load_dotenv()
    api_key = os.getenv("stockprices_API_KEY")
    report_list = list()
    for stock in required_stocks:
        url = f"https://api.finage.co.uk/last/stock/{stock}?apikey={api_key}"
        response = requests.get(url)
        if response.status_code == 200:
            stock_data = response.json()
            stock_dict = dict.fromkeys(["stock", "price"])
            stock_dict["stock"] = stock
            utils_logger.warning(f"Неудачная {stock_data}")
            stock_dict["price"] = round(stock_data.get("ask"), 2)
            report_list.append(stock_dict)
        else:
            utils_logger.warning(f"Неудачная попытка запроса курса акции, статус запроса {response.status_code}")
    return report_list
