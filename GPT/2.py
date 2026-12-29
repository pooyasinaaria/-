sales = [100, 150, 120, 180, 180, 200, 90]

def compare(a):
    max=0
    min=0
    o=0
    for i in range(len(a)-1):
        if sales[i]<sales[i+1]:
            max+=1
        elif sales[i]>sales[i+1]:
            min+=1
        else:
            o+=1
    return max,min,o


print(compare(sales))