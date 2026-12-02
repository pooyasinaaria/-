import os

menu=["1-new","2-information","3-edit","4-start","5-end"]

name_l=[]
age_l=[]
l_age_l=[]
u_age_l=[]
city_l=[]
ehraz_l=[]
vip_l=[]
photo_l=[]
user_name_l=[]
block_l=[]

x=0
while x!=5:
    for i in menu:
        print(i)
    x=int(input("enter add :"))




    # 1 - new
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

        name_l.append(name)
        age_l.append(age)
        l_age_l.append(l_age)
        u_age_l.append(u_age)
        city_l.append(city)
        ehraz_l.append(ehraz)
        vip_l.append(vip)
        photo_l.append(photo)
        user_name_l.append(user_name)
        block_l.append(block)

        print(" saved . your user name is  ",user_name)






        #  2- information
    elif x==2:
        user_name=input("ente r your user name  :  ")
        result=-1
        for j in range(len(user_name_l)):
            if user_name_l[j]==user_name:
                    result=j
        if result!=-1:
            print(user_name_l[result],"   ",name_l[result],"    ",age_l[result],"       ",city_l[result])

        else:
            print(" not found ")




    # 3 - edit
    elif x==3:
        user_name=input("ente r your user name  :  ")
        result=-1
        for p in range(len(user_name_l)):
            if user_name_l[p]==user_name:
                result=p
        if result!=-1:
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
            
            name_l[p]=name
            age_l[p]=age
            l_age_l[p]=l_age
            u_age_l[p]=u_age
            city_l[p]=city
            ehraz_l[p]=ehraz
            vip_l[p]=vip
            photo_l[p]=photo
            user_name_l[p]=user_name
            block_l[p]=block
            
            print(" saved ...your new user name is  ",user_name)

        else:
            print(" not found ")




    #   4--- start
    elif x==4:
        x=input("enter user name 1 :")
        y=input("enter user name 2 :")
        result=-1
        for p in range(len(user_name_l)):
            if user_name_l[p]==x:
                result=p
        if result!=-1:
            result1=-1
            for z in range(len(user_name_l)):
                if user_name_l[z]==y:
                    result1=z
            if result1!=-1:
                if age_l[p]<18 or age_l[z]<18:
                    print("kocholo")
                elif not(ehraz_l[p]) or not(ehraz_l[z]):
                    print("information naghes")
                elif not(vip_l[p]) or not(vip_l[z]):
                    print(" no  vip")
                elif photo_l[p]<2 or photo_l[z]<2:
                    print("photo ghdi")
                elif u_age_l[p]<age_l[z] or age_l[z]<l_age_l[p] or age_l[p]>u_age_l[z] or age_l[p]<l_age_l[z]:
                    print("sen mornazar nist")
                elif user_name_l[p]==block_l[z] or user_name_l[z]==block_l[p]:
                    print(" karbar masdod ")
                elif city1!=city2:
                    print(" dooori")
                else:
                    print("eshgh konid baray khodeton .....  LOVE  ")
                        









            else:
                print("not found ")


        else:
            print(" not found ")









           
'''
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