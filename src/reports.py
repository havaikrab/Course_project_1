import datetime
import json
import logging
import os
from functools import wraps
from typing import Any, Callable, Dict, Optional, TypeAlias

import pandas

from src import utils


DataFrameType: TypeAlias = pandas.DataFrame


reports_logger = logging.getLogger("reports_logger")
os.makedirs("logs/", exist_ok=True)
reports_handler = logging.FileHandler("logs/reports_logs.log", mode="w", encoding="utf-8")
reports_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
reports_handler.setFormatter(reports_formatter)
reports_logger.addHandler(reports_handler)
reports_logger.setLevel(logging.WARNING)


def reports_logger_decorator(func: Callable) -> Callable:
    """Производит логирование переданной функции"""

    @wraps(func)
    def inner(*args: tuple, **kwargs: dict) -> Any:
        """Оборачивает переданную выше функцию в шаблон логирования,
        возвращает результат работы функции или пустую строку, если возникло исключение"""

        reports_logger.info(f"Функция {func} вызвана с аргументами {args} {kwargs}")
        try:
            result = func(*args, **kwargs)
            reports_logger.info(f"Результат работы функции {func} успешно возвращен")
            return result
        except Exception as exc:
            reports_logger.error(f"В результате вызова функции {func} произошла ошибка {type(exc)}: {exc}")
            return "Ошибка обработки"

    return inner


def write_to_file(filename: str = "reports\\reports.json") -> Callable:
    """Декоратор, сохраняющий результат вызова декорированной функции в файл,
    принимает имя файла для записи в качестве аргумента,
    по умолчанию производит запись в файл reports/reports.json в корне проекта"""

    def decorator(func: Callable) -> Callable:
        """Декоратор, принимает декорируемую функцию в качестве аргумента"""

        @wraps(func)
        def wrapper(*args: tuple, **kwargs: dict) -> Any:
            """Декоратор, принимающий аргументы, передаваемые оборачиваемой функции,
            возвращает результат вызова функции, а также записывает этот результат в вышеуказанный файл"""

            try:
                result = func(*args, **kwargs)
                if "\\" in filename:
                    directory_list = filename.split("\\")
                    directory = "\\".join(directory_list[:-1])
                    os.makedirs(directory, exist_ok=True)
                with open(filename, "w", encoding="utf-8") as file:
                    file.write(result)
                return result
            except Exception:
                return json.dumps("Ошибка обработки", ensure_ascii=False)

        return wrapper

    return decorator


def spending_by_category(data_base: pandas.DataFrame, category: str, date: Optional[str] = None) -> str:
    """Принимает объект DateFrame, строку с названием категории и соответствующего столбца в DataFrame и, опционально,
    строку даты в формате YYYY-mm-dd. Возвращает DataFrame, отфильтрованный по названию категории и за 3 месяца
    до указанной даты. Если дата не указана, то по умолчанию параметр принимается равным настоящей дате."""

    get_successful_transactions = reports_logger_decorator(utils.get_successful_transactions)
    format_date = reports_logger_decorator(utils.format_date)

    if not date:
        date = str(datetime.datetime.now())[:10]
    date_object = datetime.datetime.strptime(date, "%Y-%m-%d")
    if date_object.month < 4:
        year = date_object.year - 1
        month = date_object.month + 9
        start_date_object = date_object.replace(year=year, month=month)
    elif date_object.month == 5 and date_object.day == 29 and date_object.year % 4 == 0:
        start_date_object = date_object.replace(month=2, day=29)
    elif date_object.month == 5 and date_object.day > 28:
        start_date_object = date_object.replace(month=3, day=1)
    elif str(date_object)[5:10] == "07-31" or str(date_object)[5:10] == "12-31":
        month = date_object.month - 2
        start_date_object = date_object.replace(month=month, day=1)
    else:
        month = date_object.month - 3
        start_date_object = date_object.replace(month=month)
    start_date = datetime.datetime.strftime(start_date_object, "%Y-%m-%d")

    data_base["formated_date"] = data_base["Дата операции"].apply(format_date)
    filtered_data = data_base.loc[
        (data_base["formated_date"] <= date)
        & (data_base["formated_date"] >= start_date)
        & (data_base["Категория"].str.lower() == category)
    ]
    filtered_data = get_successful_transactions(filtered_data)

    currency_list = list(filtered_data["Валюта платежа"].unique())
    spent_dict: Dict[str, Any] = {"category": category, "currency_spent": {}}
    for currency in currency_list:
        filtered_by_currency_data = filtered_data[filtered_data["Валюта платежа"] == currency]
        total_currency_spent = filtered_by_currency_data["Сумма платежа"].sum()
        result_data_dict = filtered_by_currency_data[
            ["Дата операции", "Номер карты", "Сумма платежа", "Описание"]
        ].to_dict(orient="records")
        spent_dict["currency_spent"][currency] = {
            "total_spent": round(float(total_currency_spent), 2),
            "operations": result_data_dict,
        }

    return json.dumps(spent_dict, indent=4, ensure_ascii=False)
