import pytest
from src import services


def test_services_logger_decorator():
    @services.services_logger_decorator
    def some_func(name):
        return list(name)

    assert some_func("Иван") == ["И", "в", "а", "н"]


def test_services_logger_decorator_error():
    @services.services_logger_decorator
    def error_func():
        raise TypeError

    assert error_func() == "Ошибка обработки"


def test_profitable_cashback(category_cashback_data):
    assert services.profitable_cashback(category_cashback_data, 2022, 12) == {"Развлечения": 5, "Лечение": 33}


def test_profitable_cashback_invalid_data_type(invalid_data):
    with pytest.raises(AttributeError):
        assert services.profitable_cashback(invalid_data, 2026, 1)


def test_profitable_cashback_no_key(data_invalid_keys):
    with pytest.raises(KeyError):
        assert services.profitable_cashback(data_invalid_keys, 2025, 2)
