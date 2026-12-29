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
    for i in range(len(p)):
        if q>0:
            if p[i]==c:
                if s[i]>q:
                    s[i]-=q
                    z="ok"
                    return z
                else:
                    z="insufficient_stock"
                    return z
        else:
            z="invalid_qty"
            return z
    z="not_found"
    return z

x=input("enter co de  :").upper()
a=int(input('enter tedad'))
print(sell(products, stock, x, a))

