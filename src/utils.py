import pandas as pd
from typing import TypeAlias, Optional
from functools import wraps
import datetime
import logging
import os
import json
import requests
from dotenv import load_dotenv

DataFrameType: TypeAlias = pd.DataFrame

utils_logger = logging.getLogger("utils_logger")
os.makedirs("logs/", exist_ok=True)
utils_handler = logging.FileHandler("logs/utils_logs.log", mode="w", encoding="utf-8")
utils_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
utils_handler.setFormatter(utils_formatter)
utils_logger.addHandler(utils_handler)
utils_logger.setLevel(logging.DEBUG)


def utils_logger_decorator(func: callable) -> callable:
    """Производит логирование переданной функции"""

    @wraps(func)
    def inner(*args: tuple, **kwargs: dict) -> Optional[str | list | dict]:
        """Оборачивает переданную выше функцию в шаблон логирования,
        возвращает результат работы функции или пустую строку, если возникло исключение"""

        utils_logger.info(f"Функция {func} вызвана с аргументами {args} {kwargs}")
        try:
            result = func(*args, **kwargs)
            utils_logger.info(f"Результат работы функции {func} успешно возвращен")
            return result
        except Exception as exc:
            utils_logger.error(f"В результате вызова функции {func} произошла ошибка {type(exc)}: {exc}")
            return ""

    return inner


@utils_logger_decorator
def excel_file_opener(path_to_file: str) -> DataFrameType:
    """Принимает строку, содержащую путь к открываемому excel-файлу, возвращает объект DataFrame."""

    operations_data = pd.read_excel(path_to_file)
    return operations_data


@utils_logger_decorator
def format_date(date_string: str) -> str:
    """Преобразует формат строки даты из 'dd.mm.YYYY HH:MM:SS' в 'YYYY-mm-dd'"""

    date_obj = datetime.datetime.strptime(date_string, "%d.%m.%Y %H:%M:%S")
    new_date = date_obj.strftime("%Y-%m-%d")
    return new_date


@utils_logger_decorator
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


@utils_logger_decorator
def filter_by_date(data_base: DataFrameType, start_period: str, end_period: str) -> DataFrameType:
    """Принимает объект DataFrame и две строки, соответствующие начальной дате и конечной дате периода.
    Возвращает объект DataFrame с данными соответствующими переданному периоду."""

    data_base["formated_date"] = data_base["Дата операции"].apply(format_date)
    filtered_by_date_data = data_base.loc[
        (data_base["formated_date"] >= start_period) & (data_base["formated_date"] <= end_period)
    ]
    return filtered_by_date_data


@utils_logger_decorator
def aggregate_by_card_number(data_base: DataFrameType) -> list:
    """Принимает объект DataFrame, возвращает список словарей, соответствующих каждому номеру карты,
    и содержащих следующую информацию: последние 4 цифры карты, валюту карты, суммарные расходы, кешбэк"""

    aggregated_data = (
        data_base.groupby(["Номер карты", "Валюта платежа"])
        .agg({"Сумма платежа": "sum", "Кэшбэк": "sum"})
        .to_dict(orient="index")
    )
    result = dict.fromkeys(data_base.groupby("Номер карты").groups)
    for key in result.keys():
        result[key] = {"last_digits": str(key), "currencies": {}}
        for currency in aggregated_data.keys():
            if currency[0] == key:
                result[key]["currencies"].update(
                    {
                        currency[1]: {
                            "total_spent": round(aggregated_data[currency]["Сумма платежа"], 2),
                            "cashback": round(aggregated_data[currency]["Кэшбэк"], 2),
                        }
                    }
                )
    result = list(result.values())
    return result


@utils_logger_decorator
def get_successful_transactions(data_base: DataFrameType) -> DataFrameType:
    """Принимает объект DataFrame, содержащий информацию о банковских транзакциях,
    возвращает объект DataFrame, содержащий только транзакции со статусом 'ОК'"""

    data_base = data_base[data_base['Статус'] == 'OK']
    return data_base


@utils_logger_decorator
def get_top_transactions_by_payment(data_base: DataFrameType) -> list:
    """Принимает объект DataFrame, возвращает список словарей 5ти транзакций с максимальной суммой платежа,
    содержащих следующую информацию: дату, сумму, категорию, описание операции"""

    sorted_data = data_base.sort_values('Сумма операции с округлением', ascending=False).head()
    sorted_data = sorted_data.loc[:, ['Дата операции', 'Сумма платежа', 'Валюта платежа', 'Категория', 'Описание']]
    sorted_data.rename(columns={'Дата операции': "date", 'Сумма платежа': "amount", 'Валюта платежа': "currency", 'Категория': "category", 'Описание': "description"}, inplace=True)
    sorted_data["date"] = sorted_data["date"].map(lambda x: x[:10])
    result = list(sorted_data.to_dict(orient='index').values())
    return result


@utils_logger_decorator
def open_user_settings() -> dict:
    """Возвращает словарь со списками кодов валют и акций,
    актуальных для пользователя, из файла user_settings.json"""

    with open('user_settings.json', 'r', encoding='utf-8') as file:
        result = json.load(file)
        return result


@utils_logger_decorator
def get_currency_rates(requirements_dict: dict) -> list:
    """Принимает словарь, содержащий список кодов валют,
    совершает запрос курса каждой из указанных валют по отношению к рублю,
    возвращает список словарей с курсами указанных валют"""

    required_currencies = ','.join(requirements_dict.get("user_currencies"))
    load_dotenv()
    api_key = os.getenv("exchangerates_API_KEY")
    headers = {"apikey": api_key}
    url = f"https://api.apilayer.com/currency_data/live?source=RUB&currencies={required_currencies}"
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        rates_data = response.json()
        report_list = list()
        for key, value in rates_data.get('quotes').items():
            currency_dict = dict.fromkeys(['currency', 'rate'])
            currency_dict['currency'] = key[3:]
            currency_dict['rate'] = round(1 / value, 2)
            report_list.append(currency_dict)
        return report_list
    else:
        utils_logger.warning(f"Неудачная попытка запроса курса валюты, статус запроса {response.status_code}")
        return []


@utils_logger_decorator
def get_stock_prices(requirements_dict: dict) -> list:
    """Принимает словарь, содержащий список кодов валют,
    совершает запрос курса каждой из указанных валют по отношению к рублю,
    возвращает список словарей с курсами указанных валют"""

    required_stocks = requirements_dict.get("user_stocks")
    load_dotenv()
    api_key = os.getenv("stockprices_API_KEY")
    report_list = list()
    for stock in required_stocks:
        url = f'https://api.finage.co.uk/last/stock/{stock}?apikey={api_key}'
        response = requests.get(url)
        if response.status_code == 200:
            stock_data = response.json()
            stock_dict = dict.fromkeys(["stock", "price"])
            stock_dict['stock'] = stock
            utils_logger.warning(f"Неудачная {stock_data}")
            stock_dict['price'] = round(stock_data.get('ask'), 2)
            report_list.append(stock_dict)
        else:
            utils_logger.warning(f"Неудачная попытка запроса курса акции, статус запроса {response.status_code}")
    return report_list
