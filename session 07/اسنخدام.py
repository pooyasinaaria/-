#35>age>20
#sabeghe>=2
#madrak==true or sabeghe>=5

result=False
age=int(input("enter age   :"))
sabeghe=int(input("enter sabegheh  :"))
madrak=bool(int(input("enter madrak  0  or 1   :")))

if 35>=age>=20 and sabeghe>=2:
    if madrak==False:
        if sabeghe>=5:
            result=True
    else:
        result=True
if result:
    print(" estekhdam")
else:
    print(" tamam migirim")

