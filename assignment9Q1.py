def tripleelemnts(x):
    x=x*3
    return x

l1=eval(input("enter the list"))
tripl=list(map(tripleelemnts,l1))
print(tripl)