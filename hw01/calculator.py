"""
This module provides basic arithmetic functions.

It includes functions for addition, subtraction, multiplication,
and division of two numbers. The functions handle basic edge cases
such as division by zero.

Functions:
    add(x, y): Returns the sum of x and y.
    subtract(x, y): Returns the difference of x and y (x - y).
    multiply(x, y): Returns the product of x and y.
    division(x, y): Returns the quotient of x and y. Raises an error for division by zero.

"""
def add(x,y):
    """gets two values and adds them """
    
    return x + y



def subtract(x,y):
    """gets two values and subtracts them """
   
    return x - y

def multiply(x,y):
    """gets two val and multi them"""
    
    return x * y

def division(x,y):
    """gets two val and div them """
    
    if y == 0:
        return "undefined"
    return x / y


if __name__ == "__main__":
    print("Please Enter Two Numbers and operator ")
    num1 = int(input())
    num2 = int(input())
    operator = input()

    if operator == "+":
        print(add(num1,num2))

    if operator == "-":

        print(subtract(num1,num2))
    if operator == "*":
        print(multiply(num1,num2))

    if operator == "/":
        print(division(num1,num2))