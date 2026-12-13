import unittest

from archflow.search import calculate


class CalculatorTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(calculate("2 + 3 * 4"), "14")

    def test_parentheses(self):
        self.assertEqual(calculate("(10 - 4) / 2"), "3")

    def test_fraction(self):
        self.assertEqual(calculate("1 / 4"), "0.25")

    def test_negative_values(self):
        self.assertEqual(calculate("-5 + 2"), "-3")

    def test_small_power(self):
        self.assertEqual(calculate("2 ** 8"), "256")

    def test_rejects_python_execution(self):
        self.assertIsNone(calculate("__import__('os').system('id')"))

    def test_rejects_names(self):
        self.assertIsNone(calculate("secret + 2"))

    def test_division_by_zero(self):
        self.assertIsNone(calculate("4 / 0"))

    def test_rejects_large_expression(self):
        self.assertIsNone(calculate("100000000 * 100000000"))


if __name__ == "__main__":
    unittest.main()
