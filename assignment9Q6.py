from functools import *
def cou(x,y):
        return x+y
l1=eval(input("Enter list :"))
p=reduce(cou,map(lambda c:1 if c>0 else 0,l1))
n=reduce(cou,map(lambda c:1 if c<0 else 0,l1))
z=reduce(cou,map(lambda c:1 if c==0 else 0,l1))
print(f"Positive ratio = {p}:{len(l1)}")
print(f"Negative ratio = {n}:{len(l1)}")
print(f"Zeros ratio = {z}:{len(l1)}")