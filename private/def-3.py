lst=[]


def aval(a):
    if a<2:
        return False
    for i in range(2,a):
        if a%i==0:
            return False
    return True


for i in range(1,100):
    x=aval(i)
    if x==True:
        lst.append(i)

print(lst)


