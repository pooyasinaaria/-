lst=[]
x=int(input('enter  number   :'))
while x!=0:
    lst.append(x)
    x=int(input('enter  number   :'))
print('list add')
y=int(input('enter your number  :'))

def number(lst,y):
    count=0
    for i in lst:
        if i==y:
            count+=1
    return count

c=number(lst,y)
print(c)

