y=[]
def low(x):
    return x.upper()
def high(x):
    return x.lower()
def duplicate(x):
    global y
    if x not in y:
        y.append(x)
        return x
l=eval(input("Enter list with characters :"))
x=list(filter(lambda x:x is not None,map(duplicate,l)))
l1=list(map(low,x))
l2=list(map(high,x))
print(l1)
print(l2)