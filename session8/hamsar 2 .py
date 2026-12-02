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
        os.system("cls")

        print(" saved . your user name is  ",user_name)






        #  2- information
    elif x==2:
        user_name=input("ente r your user name  :  ")
        result=-1
        for j in range(len(user_name_l)):
            if user_name_l[j]==user_name:
                    result=j
        if result!=-1:
            os.system("cls")
            print(user_name_l[result],"   ",name_l[result],"    ",age_l[result],"       ",city_l[result])

        else:
            os.system("cls")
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
            os.system("cls")
            print(" saved ...your new user name is  ",user_name)
            

        else:
            os.system("cls")
            print(" not found ")




        #   4--- start
    elif x==4:
        o=input("enter user name 1 :")
        y=input("enter user name 2 :")
        result=-1
        for p in range(len(user_name_l)):
            if user_name_l[p]==o:
                result=p
        if result!=-1:
            result1=-1
            for z in range(len(user_name_l)):
                if user_name_l[z]==y:
                    result1=z
            if result1!=-1:
                if age_l[result]<18 or age_l[result1]<18:
                    os.system("cls")
                    print("kocholo")
                elif not(ehraz_l[result]) or not(ehraz_l[result1]):
                    os.system("cls")
                    print("information naghes")
                elif not(vip_l[result]) or not(vip_l[result1]):
                    os.system("cls")
                    print(" no  vip")
                elif photo_l[result]<2 or photo_l[result1]<2:
                    os.system("cls")
                    print("photo ghdi")
                elif u_age_l[result]<age_l[result1] or age_l[result1]<l_age_l[result] or age_l[result]>u_age_l[result1] or age_l[result]<l_age_l[result1]:
                    os.system("cls")
                    print("sen mornazar nist")
                elif user_name_l[result]==block_l[result1] or user_name_l[result1]==block_l[result]:
                    os.system("cls")
                    print(" karbar masdod ")
                elif city_l[result]!=city_l[result1]:
                    os.system("cls")
                    print(" dooori")
                else:
                    os.system("cls")
                    print("eshgh konid baray khodeton .....  LOVE  ")

            else:
                os.system("cls")
                print("not found ")


        else:
            os.system("cls")
            print(" not found ")




    # 5 --- exit
    elif x==5:
        pass

os.system("cls")
print("bye bye ")
