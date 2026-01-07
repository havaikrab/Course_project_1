import pytest
from src import views



def test_view_logger_decorator():
    @views.views_logger_decorator
    def some_func(name):
        return list(name)

    assert some_func("Иван") == ["И", "в", "а", "н"]


def test_utils_logger_decorator_error():
    @views.views_logger_decorator
    def error_func():
        raise TypeError

    assert error_func() == ""