import os

menu=["1-new","2-information","3-edit","4-start","5-end"]
x=0
while x!=5:
    for i in menu:
        print(i)
    x=int(input("enter add :"))
    if x==1:
        name=input("enter name = ")
        age=int(input("enter age : "))
        l_age=int(input("enter l age : "))
        u_age=int(input("enter  u age  :"))
        city=input("enter  your city  :")
        ehraz=bool(int(input("enter ehraz  0 or 1  :")))
        vip=bool(int(input("enter vip   0 or  1  :")))
        photo=int(input("enter photo  :"))
        user_name=name+str(age)
        block=input("enter your  block contact : ")


print(" bye bye ")






'''name1=input("enter name = ")
age1=int(input("enter age : "))
l_age1=int(input("enter l age : "))
u_age1=int(input("enter  u age  :"))
city1=input("enter  your city  :")
masafat1=int(input("enter   masafat  :"))
ehraz1=bool(int(input("enter ehraz  0 or 1  :")))
vip1=bool(int(input("enter vip   0 or  1  :")))
photo1=int(input("enter photo  :"))
user_name1=name1+str(age1)
block1=input("enter your  block contact : ")

name2=input("enter name = ")
age2=int(input("enter age : "))
l_age2=int(input("enter l age : "))
u_age2=int(input("enter  u age  :"))
city2=input("enter  your city  :")
masafat2=int(input("enter   masafat  :"))
ehraz2=bool(int(input("enter ehraz  0 or 1  :")))
vip2=bool(int(input("enter vip   0 or  1  :")))
photo2=int(input("enter photo  :"))
user_name2=name2+str(age2)
block2=input("enter your block contact   :")

os.system("cls")

if age1<18 or age2<18:
    print("kocholo")
elif not(ehraz1) or not(ehraz2):
    print("information naghes")
elif not(vip1) or not(vip2):
    print(" no  vip")
elif photo1<2 or photo2<2:
    print("photo ghdi")
elif u_age1<age2 or age2<l_age1 or age1>u_age2 or age1<l_age2:
    print("sen mornazar nist")
elif user_name1==block2 or user_name2==block1:
    print(" karbar masdod ")
elif city1!=city2:
    print(" dooori")
else:
    print("eshgh konid baray khodeton .....  LOVE  ")
'''