import pytest
import pandas as pd


@pytest.fixture
def wrong_path_to_file():
    return 'path_to/file_not_exist.txt'

@pytest.fixture
def data_for_test_filter_by_date():
    data = {'Дата операции': ['30.12.2015 19:18:22', '06.07.2018 14:29:32', '28.05.2020 19:44:22', '23.10.2023 16:02:39'], 'Описание': ['Открытие', 'Пополнение', 'Списание', 'Закрытие']}
    return pd.DataFrame(data)


@pytest.fixture
def invalid_data():
    return ''


@pytest.fixture
def data_invalid_date_key():
    data = {'дата_операции': ['30.12.2015 19:18:22', '06.07.2018 14:29:32', '28.05.2020 19:44:22', '23.10.2023 16:02:39'], 'Описание': ['Открытие', 'Пополнение', 'Списание', 'Закрытие']}
    return pd.DataFrame(data)