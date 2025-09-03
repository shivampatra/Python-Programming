
l1=eval(input("Enter the 1st list : "))
l2=eval(input("Enter the 2nd list : "))
ins=list(filter(lambda x:x in l1 and x in l2,l1))
print(ins)
