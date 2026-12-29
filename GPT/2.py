sales = [100, 150, 120, 180, 180, 200, 90]

def compare(a):
    max=0
    min=0
    o=0
    for i in range(len(a)-1):
        if a[i]<a[i+1]:
            max+=1
        elif a[i]>a[i+1]:
            min+=1
        else:
            o+=1
    return max,min,o


def trend(a):
    s,d,f=compare(a)
    if s>d:
        x="up"
    elif s<d:
        x="down"
    else:
        x="stable"
    return x



print(compare(sales))

print(trend(sales))