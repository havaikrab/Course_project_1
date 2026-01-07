import datetime
import json

from src import utils


def main_page(date_now: str) -> str:
    """Принимает строку даты, возвращает словарь с ключами:
    приветствие в зависимости от времени суток,
    карты - список словарей-карт, содержащих последние 4 цифры номера карты, расходы и кэшбэк в текущем месяце,
    топ 5 транзакций по величине суммы с начала месяца,
    курс интересующих пользователя валют в настоящее время,
    стоимость акций, интересующих пользователя в настоящее время."""

    date_object = datetime.datetime.strptime(date_now, "%Y-%m-%d %H:%M:%S")
    start_date_object = date_object.replace(day=1, year=2021)   #исправить year
    start_period = start_date_object.strftime('%Y-%m-%d')
    end_period = date_now[:10]
    user_settings = utils.open_user_settings()
    result_data = utils.excel_file_opener('data/operations.xlsx')
    result_data = utils.filter_by_date(result_data, start_period, end_period)
    result_data = utils.get_successful_transactions(result_data)
    result = dict.fromkeys(["greeting", "cards", "top_transactions", "currency_rates", "stock_prices"])

    greeting = utils.greeting_by_time
    result["greeting"] = greeting()

    cards_specifications = utils.aggregate_by_card_number(result_data)
    result["cards"] = cards_specifications

    top_transactions = utils.get_top_transactions_by_payment(result_data)
    result["top_transactions"] = top_transactions

    currencies_rates = utils.get_currency_rates(user_settings)
    result["currency_rates"] = currencies_rates

    stock_prices = utils.get_stock_prices(user_settings)
    result["stock_prices"] = stock_prices

    result = json.dumps(result, indent=4, ensure_ascii=False)
    return result


