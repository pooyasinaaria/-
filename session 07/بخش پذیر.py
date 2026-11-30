number=int(input("enter number  : "))
result=False
if number%3==0 or number%5==0 or number%7==0:
    result=True
if result:
    print("OK")
else:
    print(" not ok")