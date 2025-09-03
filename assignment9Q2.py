l1=eval(input("enter the list1"))
l2=eval(input("enter the list2"))
l3=eval(input("enter the list3--"))

add=list(map(lambda x,y,z:x+y+z, l1,l2,l3))
print(add)
