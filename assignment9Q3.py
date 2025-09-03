base=eval(input("enter the list1"))
power=eval(input("enter the list2"))
rais=list(map(lambda x,y:x**y,base,power))
print(rais)