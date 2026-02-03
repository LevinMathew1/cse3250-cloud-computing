import unittest
# Assuming your original code is in a file named math_ops.py
from calculator import add, subtract, multiply, division

class TestMathOperations(unittest.TestCase):

    def test_add(self):
        self.assertEqual(add(10, 5), 15)
        self.assertEqual(add(-1, 1), 0)
        self.assertEqual(add(-1, -1), -2)

    def test_subtract(self):
        self.assertEqual(subtract(10, 5), 5)
        self.assertEqual(subtract(5, 10), -5)
        self.assertEqual(subtract(-1, -1), 0)

    def test_multiply(self):
        self.assertEqual(multiply(10, 5), 50)
        self.assertEqual(multiply(-1, 5), -5)
        self.assertEqual(multiply(0, 100), 0)

    def test_division(self):
        self.assertEqual(division(10, 2), 5.0)
        self.assertEqual(division(5, 2), 2.5)
        # Testing your specific return value for 0
        self.assertEqual(division(10, 0), "undefined")

if __name__ == '__main__':
    unittest.main()