lis=eval(input("enter a list"))
searc=int(input("enter the element to be searched"))
flag=False
z=lambda lis:lis==searc
for i in lis:
    if z(i):
        flag=True
        break

if flag==True:
        print("the searching element is present",searc)
else:
        print("the searching element is not present",searc)


        
    

