q="y"
import os
while q=="y":
    x=False
    while not(x):
        name=input("enter your name :")
        code=input("enter enter code :")
        x=True
        if not(name):
            print("r name")
            x=False
        elif not(code):
            print('r code')
            x=False

    age=int(input("enter your age :"))
    v=input("enter v  ac or in :")
    if age<18:
        print(" go to home - small age")
    elif v=="in":
         print(" go to home - ozviat inactive")
    else:
        t=False
        while not(t):
            d=int(input("enter d  betwen 1-3  :"))         
            if d==1 and len(code)==6:
                print('welcome')
                t=True
            elif d==2 and len(code)==6 and age>=21:
                print("welcome sathe 2 ")
                t=True
            elif d==3  and age>=25:
                k=False
                for i in code:
                    for j in range(10):
                        j=str(j)
                        if i==j:
                            k=True
                if k==True:
                    print('welcom')
                    t=True
            else:
                print("d invalid")
    q=input("enter q   y or n")
    os.system("cls")

print("good luck")