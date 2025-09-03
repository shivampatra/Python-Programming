def check(num):
        if num == 1:
            return 'one'
        elif num == 2:
            return 'two'
        elif num == 3:
            return 'three'
        elif num == 4:
            return 'four'
        elif num == 5:
            return 'five'
        elif num == 6:
            return 'six'
        elif num == 7:
            return 'seven'
        elif num == 8:
            return 'eight'
        elif num == 9:
            return 'nine'
ans=[]
lis=eval(input("enter a list : "))
tup=eval(input("enter a tuple : "))
x=list(map(check,lis))
y=list(map(check,tup))
ans.extend(x)
ans.extend(y)
print(ans)