import datetime
import pandas
import logging
import os
import csv
from functools import wraps
from typing import Optional, TypeAlias
from src import utils

DataFrameType: TypeAlias = pandas.DataFrame


reports_logger = logging.getLogger("reports_logger")
os.makedirs("logs/", exist_ok=True)
reports_handler = logging.FileHandler("logs/reports_logs.log", mode="w", encoding="utf-8")
reports_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
reports_handler.setFormatter(reports_formatter)
reports_logger.addHandler(reports_handler)
reports_logger.setLevel(logging.DEBUG)


def reports_logger_decorator(func: callable) -> callable:
    """Производит логирование переданной функции"""

    @wraps(func)
    def inner(*args: tuple, **kwargs: dict) -> Optional[str | list | dict | DataFrameType]:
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


def write_to_file(filename: str = "reports/reports.csv") -> callable:
    """Декоратор, сохраняющий результат вызова декорированной функции в CSV-файл,
    принимает имя файла для записи в качестве аргумента,
    по умолчанию производит запись в файл reports/reports.csv в корне проекта"""

    def decorator(func: callable) -> callable:
        """Декоратор, принимает декорируемую функцию в качестве аргумента"""

        @wraps(func)
        def wrapper(*args: tuple, **kwargs: dict) -> Optional[DataFrameType | str]:
            """Декоратор, принимающий аргументы, передаваемые оборачиваемой функции,
            возвращает результат вызова функции, а также записывает этот результат в вышеуказанный файл"""

            try:
                result = func(*args, **kwargs)
                result_to_write = result.to_dict(orient="split")
                if "/" in filename:
                    directory = filename.split("/")
                    directory = "/".join(directory[:-1])
                    os.makedirs(directory, exist_ok=True)
                with open(filename, "a", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow(result_to_write["columns"])
                    for i in result_to_write["data"]:
                        writer.writerow(i)
                return result
            except Exception:
                return "Ошибка обработки"

        return wrapper

    return decorator


def spending_by_category(data_base: pandas.DataFrame, category: str, date: Optional[str] = None) -> pandas.DataFrame:
    """Принимает объект DateFrame, строку с названием категории и соответствующего столбца в DataFrame и, опционально,
    строку даты в формате YYYY-mm-dd. Возвращает DataFrame, отфильтрованный по названию категории и за 3 месяца
    до указанной даты. Если дата не указана, то по умолчанию параметр принимается равным настоящей дате."""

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

    data_base["formated_date"] = data_base["Дата операции"].apply(utils.format_date)
    filtered_data = data_base.loc[
        (data_base["formated_date"] <= date)
        & (data_base["formated_date"] >= start_date)
        & (data_base["Категория"] == category)
    ]
    del filtered_data["formated_date"]
    return filtered_data
