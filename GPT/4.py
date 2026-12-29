products = ["P101", "P205", "P109"]
stock = [10, 5, 8]


def find(a, code):
    y=-1
    for i in range(len(a)):
        if a[i]==code:
            y=i
            return y
    return y


def sell(p, s, c, q):
    y=find(p, c)
    if q<=0:
        return "invalid_qty"
    elif y<0:
        return "not found"
    elif s[y]>=q:
        s[y]-=q
        return "ok"
    return "insufficient_stock"
        
    

x=input("enter co de  :").upper()
a=int(input('enter tedad'))
print(sell(products, stock, x, a))

