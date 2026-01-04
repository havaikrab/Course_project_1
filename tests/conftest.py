import pytest
import pandas as pd


@pytest.fixture
def wrong_path_to_file():
    return "path_to/file_not_exist.txt"


@pytest.fixture
def some_test_data():
    data = {
        "Дата операции": ["30.12.2015 19:18:22", "06.07.2018 14:29:32", "28.05.2020 19:44:22", "23.10.2023 16:02:39"],
        "Номер карты": ["*1234", "*4321", "*1234", "*4321"],
        "Сумма платежа": [100, -250.33, -555.11, 200],
        "Валюта платежа": ["RUB", "RUB", "RUB", "USD"],
        "Кэшбэк": [None, 2, 5, None],
    }
    return pd.DataFrame(data)


@pytest.fixture
def invalid_data():
    return ""


@pytest.fixture
def data_invalid_keys():
    data = {
        "дата_операции": ["30.12.2015 19:18:22", "06.07.2018 14:29:32", "28.05.2020 19:44:22", "23.10.2023 16:02:39"],
        "номер_карты": ["*1234", "*4321", "*1234", "*4321"],
        "cумма_платежа": [100, -250.33, -555.11, 200],
        "кЕшбЕк": [None, 2, 5, None],
    }
    return pd.DataFrame(data)
