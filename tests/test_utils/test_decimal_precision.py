import random

from chemspyd.utils.precision import decimal_precision


def test_decimal_precision():
    class Obj:  # this is because `decimal_precision` is used for methods
        @decimal_precision
        def wrapped_function(self, a: float, b: float):
            return a, b

    value_1 = random.random()
    value_2 = random.random()

    precised_value_1, precised_value_2 = Obj().wrapped_function(value_1, value_2)
    assert float(precised_value_1) == round(value_1, 3)
    assert float(precised_value_2) == round(value_2, 3)
