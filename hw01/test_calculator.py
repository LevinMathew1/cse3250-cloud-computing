import unittest
# Assuming your original code is in a file named math_ops.py
from calculator import add, subtract, multiply, division

class TestMathOperations(unittest.TestCase):
    """testing main math operations for the calculator app """

    def test_add(self):
        """testing add functions"""
        self.assertEqual(add(10, 5), 15)
        self.assertEqual(add(-1, 1), 0)
        self.assertEqual(add(-1, -1), -2)

    def test_subtract(self):
        """testing subtraction functions"""
        self.assertEqual(subtract(10, 5), 5)
        self.assertEqual(subtract(5, 10), -5)
        self.assertEqual(subtract(-1, -1), 0)

    def test_multiply(self):
        """testing multiply function """
        self.assertEqual(multiply(10, 5), 50)
        self.assertEqual(multiply(-1, 5), -5)
        self.assertEqual(multiply(0, 100), 0)

    def test_division(self):
        """testing division function and especially when dividing by 0 """
        self.assertEqual(division(10, 2), 5.0)
        self.assertEqual(division(5, 2), 2.5)
        # Testing your specific return value for 0
        self.assertEqual(division(10, 0), "undefined")

if __name__ == '__main__':
    """just run function """
    unittest.main()