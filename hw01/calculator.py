"""
This module provides basic arithmetic functions.

Functions:
    add(num_x, num_y): Returns the sum of num_x and num_y.
    subtract(num_x, num_y): Returns the difference of num_x and num_y.
    multiply(num_x, num_y): Returns the product of num_x and num_y.
    division(num_x, num_y): Returns the quotient of num_x and num_y.
"""

def add(num_x, num_y):
    """gets two values and adds them """
    return num_x + num_y

def subtract(num_x, num_y):
    """gets two values and subtracts them """
    return num_x - num_y

def multiply(num_x, num_y):
    """gets two val and multi them"""
    return num_x * num_y

def division(num_x, num_y):
    """gets two val and div them """
    if num_y == 0:
        return "undefined"
    return num_x / num_y

if __name__ == "__main__":
    print("Please Enter Two Numbers and operator ")
    num1 = int(input())
    num2 = int(input())
    operator = input()

    if operator == "+":
        print(add(num1, num2))
    elif operator == "-":
        print(subtract(num1, num2))
    elif operator == "*":
        print(multiply(num1, num2))
    elif operator == "/":
        print(division(num1, num2))
