import datetime
import json
import os

from src import reports, services, utils, views


BASE_DIR = os.path.dirname(__file__)


def main() -> None:
    """Функция взаимодействия с пользователем.
    При запуске выводит в консоль JSON-строку, соответствующую результату вызова функции views.main_page.
    Предлагает ознакомиться с выгодными категориями повышенного кэшбэка.
    При необходимости выводит в консоль результаты статистики по начислениям кэшбэка.
    Предлагает ознакомиться с расходами за определенный трехмесячный период по категориям.
    Предлагает сохранить отчет о тратах по категориям в файл."""

    excel_file_opener = services.services_logger_decorator(utils.excel_file_opener)
    operations_data = excel_file_opener("data/operations.xlsx")

    now_object = datetime.datetime.now()
    time_now = now_object.strftime("%Y-%m-%d %H:%M:%S")
    main_page = views.main_page(time_now)
    print(main_page)

    print("Желаете ли вы ознакомиться со статистикой начисления кэшбэка? Да / Нет")
    while True:
        services_answer = input().lower()
        if services_answer != "нет" and services_answer != "да":
            print("Извините, ваш ответ не ясен, пожалуйста, введите: ДА или НЕТ")
        elif services_answer == "нет":
            break
        else:
            print("Укажите числами год и месяц в качестве периода статистики по начислениям кэшбэка.")
            while True:
                year_str = input("Год ")
                month_str = input("Месяц ")
                valid_date = True
                if year_str == "" or month_str == "":
                    valid_date = False
                else:
                    for i in year_str + month_str:
                        if not i.isdigit():
                            valid_date = False
                if valid_date and 1 <= int(month_str) <= 12 and len(year_str) == 4:
                    profitable_cashback = services.services_logger_decorator(services.profitable_cashback)
                    cashback_statistic = profitable_cashback(operations_data, int(year_str), int(month_str))
                    parsed_cashback_statistic = json.loads(cashback_statistic)
                    if parsed_cashback_statistic == {}:
                        print("В указанный период не было начислений кэшбэка")
                    else:
                        print("Суммарные начисления кэшбэка по категориям в указанный период.")
                        print(cashback_statistic)
                    break
                else:
                    print("Укажите корректные значения Года и Месяца.")
            break

    print("Желаете ли вы ознакомиться со статистикой операций по какой-либо категории? Да / Нет")
    while True:
        reports_answer = input().lower()
        if reports_answer != "нет" and reports_answer != "да":
            print("Извините, ваш ответ не ясен, пожалуйста, введите: ДА или НЕТ")
        elif reports_answer == "нет":
            break
        else:
            spending_by_category = reports.spending_by_category
            print("Введите название, интересующей вас категории операций")
            user_category_answer = input().lower()
            print(
                """Введите дату в формате День-Месяц-Год через дефис или нажмите Enter.
Статистика по категории будет предоставлена за трехмесячный период, предшествующий введенной дате.
Если нажать Enter статистика будет предоставлена за последние три месяца относительно настоящей даты"""
            )
            while True:
                user_date = None
                user_date_answer = input()
                if user_date_answer == "":
                    break
                else:
                    try:
                        user_date_object = datetime.datetime.strptime(user_date_answer, "%d-%m-%Y")
                        user_date = user_date_object.strftime("%Y-%m-%d")[:10]
                        break
                    except Exception:
                        print(
                            """Некорректный ввод.
Пожалуйста введите дату в формате День-Месяц-Год через дефис или нажмите Enter."""
                        )

            print("Желаете ли вы получить файл с отчетом об операциях выбранной категории? Да / Нет")
            while True:
                save_to_file_answer = input().lower()
                if save_to_file_answer != "нет" and save_to_file_answer != "да":
                    print("Извините, ваш ответ не ясен, пожалуйста, введите: ДА или НЕТ")
                elif save_to_file_answer == "нет":
                    spending_by_category = reports.reports_logger_decorator(spending_by_category)
                    break

                else:
                    print("По умолчанию, отчет будет сохранен в файл reports.json, полный путь к файлу:")
                    print(f"{BASE_DIR}\\reports\\reports.json")
                    print("Если предложенный путь к файлу отчета вас устраивает, просто нажмите Enter")
                    print(f"Если желаете изменить файл для сохранения отчета, введите его название без {BASE_DIR}\\")
                    user_filename_answer = input()
                    if user_filename_answer == "":
                        path_to_file = "reports\\reports.json"
                    else:
                        path_to_file = user_filename_answer.replace("/", "\\")
                        path_to_file = path_to_file.lstrip("\\")
                        print(f"Отчет будет сохранен в файл {BASE_DIR}\\{path_to_file}")
                    spending_by_category = reports.write_to_file(filename=path_to_file)(spending_by_category)
                    spending_by_category = reports.reports_logger_decorator(spending_by_category)
                    break
            spending_statistic = spending_by_category(operations_data, user_category_answer, user_date)
            parsed_spending_statistic = json.loads(spending_statistic)
            if parsed_spending_statistic == {"category": user_category_answer, "currency_spent": {}}:
                print(
                    """В заданный период не было совершено операций указанной категории.
Возможно, название категории, расчетный период или название файла для сохранения отчета были указаны с ошибкой"""
                )
            else:
                print(spending_statistic)
            break


if __name__ == "__main__":
    main()
