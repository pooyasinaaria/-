
stock = {"P101":10, "P205":5, "P109":8}


def sell(s, c, q):
    if q<=0:
        return "invalid_qty"
    elif c not in s:
        return "not found"
    elif s[c]>=q:
        s[c]-=q
        return "ok"
    return "insufficient_stock"
        
    

x=input("enter co de  :").upper()
a=int(input('enter tedad'))
print(sell(stock, x, a))

