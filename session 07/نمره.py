#3 * number
#avg>=12
#number s >=10
# abs<=3


a=float(input("enter number 1 :"))
b=float(input("enter number 2 :"))
c=float(input("enter number 3 :"))
abs=int(input("enter your abse  :"))
avg=(a+b+c)/3

result=False
if a>=10 and b>=10 and c>=10 and avg>=12 and abs<=3:
    result=True
if result:
    print("ghabol")
else:
    print("rad")