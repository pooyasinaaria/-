#age>=18
#bedehi==false
#money>=30    or money>=15 and zamen==true

age =int(input("enter age   :"))
bedehi=bool(int(input("enter bedehi    0 or 1   :")))
money=int(input("enter money   :"))
zamen=bool(int(input("enter zamen   0or 1  :")))

result=False
if age>=18 and bedehi==False and money>=15:
    if money>=30 or zamen==True:
        result=True
if result:
    print(" befarmaiid")
else:
    print(" joloi vam ro bastan ")
