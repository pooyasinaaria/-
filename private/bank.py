import os
menu=["1 - sign up","2 - sign in ","0 - exit"]
menu1=["1 - import","2 - output","3 - inventory","0 - exit"]
usernamel=[]
password_l=[]
inventory_l=[]

a=-1
while a!=0:
    for i in menu:
        print(i)
    a=int(input("enter your choice  :"))

# select 1
    if a==1:
        username=input("enter user name :")
        password=input("enter password :")
        password2=input("confirm your password :")
        inventory=int(input("enter your inventory  :"))
        if password==password2:
            if username not in (usernamel):
                usernamel.append(username)
                password_l.append(password)
                inventory_l.append(inventory)
                os.system("cls")
                print(" your account is created")
            else:
                os.system("cls")
                print(" The username is already in use. ")
        else:
            os.system("cls")
            print(" your password not equal ")
# select 2
    elif a==2:
        username=input("enter user name :")
        password=input("enter password :")
        result1=-1
        for i in range(len(usernamel)):
            if usernamel[i]==username and password_l[i]==password:
                result1=i       
        if result1!=-1:
            os.system("cls")
            print("welcom")
            a=-5
            while a!=0:

                # select 1 in account

                for i in menu1:
                    print(i)
                a=int(input("enter your select :"))
                if a==1:
                    im=int(input("enter your money  :"))
                    if im>=0:
                        inventory_l[result1]=inventory_l[result1]+im
                        os.system("cls")
                        print(" variz shod  . your new inventory is :",inventory_l[result1])
                    else:
                        os.system("cls")
                        print(" kholiii ? ")

                # select 2 in account

                elif a==2:
                    ou=int(input("enter your money  :"))
                    z=inventory_l[result1]-ou
                    if z>=0:
                        inventory_l[result1]=inventory_l[result1]-ou
                        os.system("cls")
                        print(" bardasht shod  . your new inventory is :",inventory_l[result1])
                    else:
                        os.system("cls")
                        print(" mojodi kafi  nist ")

                # select 3 in account

                elif a==3:
                    os.system("cls")
                    print(" your  inventory is :",inventory_l[result1])

        else:
            os.system("cls")
            print(" user or pass is incorrectc")

os.system("cls")
print("  bye  bye ")





