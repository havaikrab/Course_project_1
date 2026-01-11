import datetime
import json
import logging
import os
from functools import wraps
from typing import Any, Callable, TypeAlias

import pandas

from src import utils


DataFrameType: TypeAlias = pandas.DataFrame


services_logger = logging.getLogger("services_logger")
os.makedirs("logs/", exist_ok=True)
services_handler = logging.FileHandler("logs/services_logs.log", mode="w", encoding="utf-8")
services_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
services_handler.setFormatter(services_formatter)
services_logger.addHandler(services_handler)
services_logger.setLevel(logging.WARNING)


def services_logger_decorator(func: Callable) -> Callable:
    """Производит логирование переданной функции"""

    @wraps(func)
    def inner(*args: tuple, **kwargs: dict) -> Any:
        """Оборачивает переданную выше функцию в шаблон логирования,
        возвращает результат работы функции или пустую строку, если возникло исключение"""

        services_logger.info(f"Функция {func} вызвана с аргументами {args} {kwargs}")
        try:
            result = func(*args, **kwargs)
            services_logger.info(f"Результат работы функции {func} успешно возвращен")
            return result
        except Exception as exc:
            services_logger.error(f"В результате вызова функции {func} произошла ошибка {type(exc)}: {exc}")
            return "Ошибка обработки"

    return inner


def profitable_cashback(data_base: DataFrameType, year: int, month: int) -> str:
    """Принимает объект DataFrame, и значения Год и Месяц, возвращает JSON-строку со словарем содержащим:
    ключи - категории транзакций в заданный период с кэшбэком, не равным 0,
    значения - суммарный кэшбэк для каждого ключа-категории"""

    format_date = services_logger_decorator(utils.format_date)

    period_date_object = datetime.datetime(year, month, 1)
    period = period_date_object.strftime("%Y-%m-%d")[:7]

    data_base = data_base.loc[:, ["Дата операции", "Кэшбэк", "Категория"]]
    data_base["formated_date"] = data_base["Дата операции"].apply(format_date)
    data_base = data_base.loc[(data_base["formated_date"].str.startswith(period)) & data_base["Кэшбэк"].notnull()]

    cashback_by_category = data_base.groupby("Категория")
    cashback_by_category_grouped = cashback_by_category["Кэшбэк"].sum().to_dict()
    cashback_by_category_json = json.dumps(cashback_by_category_grouped, indent=4, ensure_ascii=False)
    return cashback_by_category_json
