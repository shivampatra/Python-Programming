from functools import *
l=eval(input("enter city name and population"))
x=list(filter(lambda c:c[1]>1000000,l))
print(x)

#[('Mumbai',1442373),('delhi',1039555),('bangalore',883456),('goa',243252)