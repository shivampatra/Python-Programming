from functools import *
def sum(x,y):
    return x+y
def prime(n):
    c=0
    for i in range(1,n+1):
        if(n%i==0):
            c+=1
        else:
            pass
    if(c==2):
        return True
l=eval(input("Enter the list : "))
nl=list(filter(lambda x : prime(x),l))
s=reduce(sum,nl)
print(s)