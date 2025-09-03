from functools import *
s=eval(input("enter a string"))
l=s.split()
x=list(filter(lambda i:len(i)>5,l))

print(x)
