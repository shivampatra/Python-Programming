n=int(input("enter the nth element"))
a=0
b=1
l=[0,1,]
z= lambda x:a+b
for i in range(0,n-2):
    temp=z(i)
    a=b
    b=temp
    l.append(temp)
print(l)
    
    