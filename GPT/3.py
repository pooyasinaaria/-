products = ["P101", "P205", "P109", "P205"]

def find(a, code):
    y=-1
    for i in range(len(a)):
        if a[i]==code:
            y=i
            return y
    return y



y=input('enter code  :').upper()
print(find(products, y))
        
