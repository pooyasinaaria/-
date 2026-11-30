#number
#number%3 or %5  but both=false

number=int(input("enter number   :"))


result=False

# model 1 :
#if (number%3==0) != (number%5==0):
#    result=True

# model 2 :
if number%3==0 or number%5==0:
    if number%3==0 and number %5==0:
        pass
    else:
        result=True
if result:
    print("ok")
else:
    print("again")
