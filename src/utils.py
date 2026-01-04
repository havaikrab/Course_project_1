import pandas as pd
from typing import TypeAlias, Optional
from functools import wraps
import datetime
import logging
import os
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


def excel_file_opener(path_to_file: str) -> DataFrameType:
    """Принимает строку, содержащую путь к открываемому excel-файлу, возвращает объект DataFrame."""

    operations_data = pd.read_excel(path_to_file)
    utils_logger.info("Данные успешно получены")
    return operations_data


def format_date(date_string: str) -> str:
    """Преобразует формат строки даты из 'dd.mm.YYYY HH:MM:SS' в 'YYYY-mm-dd'"""

    date_obj = datetime.datetime.strptime(date_string, "%d.%m.%Y %H:%M:%S")
    new_date = date_obj.strftime("%Y-%m-%d")
    return new_date


def greeting_by_time() -> str:
    """Возвращает строку приветствия в зависимости от времени суток, например, 'Добрй день!'"""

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
    """Принимает объект DataFrame и две строки, соответстующие начальной дате и конечной дате периода.
    Возвращает обект DataFrame с данными соответствующими переданному периоду."""

    data_base["formated_date"] = data_base["Дата операции"].apply(format_date)
    filtered_by_date_data = data_base.loc[
        (data_base["formated_date"] >= start_period) & (data_base["formated_date"] <= end_period)
    ]
    return filtered_by_date_data


def aggregate_by_card_number(data_base: DataFrameType) -> list:
    """Принимает объект DataFrame, возвращает список словарей, соответствующих каждому намеру карты,
    и содержащий следующие ключи: последние 4 цифры карты, суммарне расходы, кешбэк"""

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
