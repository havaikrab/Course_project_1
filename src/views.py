import datetime
import json
import logging
import os
import pandas
from functools import wraps
from typing import Optional, TypeAlias

from src import utils

DataFrameType: TypeAlias = pandas.DataFrame

views_logger = logging.getLogger("views_logger")
os.makedirs("logs/", exist_ok=True)
views_handler = logging.FileHandler("logs/views_logs.log", mode="w", encoding="utf-8")
views_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
views_handler.setFormatter(views_formatter)
views_logger.addHandler(views_handler)
views_logger.setLevel(logging.DEBUG)


def views_logger_decorator(func: callable) -> callable:
    """Производит логирование переданной функции"""

    @wraps(func)
    def inner(*args: tuple, **kwargs: dict) -> Optional[str | list | dict | DataFrameType]:
        """Оборачивает переданную выше функцию в шаблон логирования,
        возвращает результат работы функции или пустую строку, если возникло исключение"""

        views_logger.info(f"Функция {func} вызвана с аргументами {args} {kwargs}")
        try:
            result = func(*args, **kwargs)
            views_logger.info(f"Результат работы функции {func} успешно возвращен")
            return result
        except Exception as exc:
            views_logger.error(f"В результате вызова функции {func} произошла ошибка {type(exc)}: {exc}")
            return "Ошибка обработки"

    return inner



def main_page(date_now: str) -> str:
    """Принимает строку даты, возвращает словарь с ключами:
    приветствие в зависимости от времени суток,
    карты - список словарей-карт, содержащих последние 4 цифры номера карты, расходы и кэшбэк в текущем месяце,
    топ 5 транзакций по величине суммы с начала месяца,
    курс интересующих пользователя валют в настоящее время,
    стоимость акций, интересующих пользователя в настоящее время."""

    open_user_settings = views_logger_decorator(utils.open_user_settings)
    excel_file_opener = views_logger_decorator(utils.excel_file_opener)
    filter_by_date = views_logger_decorator(utils.filter_by_date)
    get_successful_transactions = views_logger_decorator(utils.get_successful_transactions)
    greeting_by_time = views_logger_decorator(utils.greeting_by_time)
    aggregate_by_card_number = views_logger_decorator(utils.aggregate_by_card_number)
    get_top_transactions_by_payment = views_logger_decorator(utils.get_top_transactions_by_payment)
    get_currency_rates = views_logger_decorator(utils.get_currency_rates)
    get_stock_prices = views_logger_decorator(utils.get_stock_prices)

    date_object = datetime.datetime.strptime(date_now, "%Y-%m-%d %H:%M:%S")
    start_date_object = date_object.replace(day=1)
    start_period = start_date_object.strftime('%Y-%m-%d')
    end_period = date_now[:10]

    user_settings = open_user_settings()
    result_data = excel_file_opener('data/operations.xlsx')
    result_data = filter_by_date(result_data, start_period, end_period)
    result_data = get_successful_transactions(result_data)
    result = dict.fromkeys(["greeting", "cards", "top_transactions", "currency_rates", "stock_prices"])
    result["greeting"] = greeting_by_time()
    cards_specifications = aggregate_by_card_number(result_data)
    result["cards"] = cards_specifications
    top_transactions = get_top_transactions_by_payment(result_data)
    result["top_transactions"] = top_transactions
    currencies_rates = get_currency_rates(user_settings)
    result["currency_rates"] = currencies_rates
    stock_prices = get_stock_prices(user_settings)
    result["stock_prices"] = stock_prices
    result = json.dumps(result, indent=4, ensure_ascii=False)
    return result


