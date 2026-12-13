import unittest

from archflow.search import calculate


class CalculatorTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(calculate("2 + 3 * 4"), "14")

    def test_parentheses(self):
        self.assertEqual(calculate("(10 - 4) / 2"), "3.0")

    def test_rejects_python_execution(self):
        self.assertIsNone(calculate("__import__('os').system('id')"))

    def test_rejects_names(self):
        self.assertIsNone(calculate("secret + 2"))

    def test_division_by_zero(self):
        self.assertIsNone(calculate("4 / 0"))


if __name__ == "__main__":
    unittest.main()
