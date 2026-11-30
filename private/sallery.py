import os
x=False
while not(x):
    user_name=input("enter  user name : ")
    name=input("enter name : ")
    last_name=input("enter last name : ")
    age=input("enter age : ")
    h=input("enter  h : ")
    t=input("enter t :")
    x=True


    if not(user_name):
        print("r user name")
        x=False
    if not(name):
        print("r  name")
        x=False    
    if not(last_name):
        print("r  last name")
        x=False
    if not(age):
        print("r  age")
        x=False
    if not(h):
        print("r  h")
        x=False
    if not(t):
        print("r t")
        x=False
    

age=int(age)
h=int(h)
t=int(t)
os.system("cls")
if age>=16:
    sallery=h*(t*100000)
    sallery_kh=sallery*0.69
    print("mr",name,last_name," / ","your sallery is  ",int(sallery_kh))
else:
    print("go to home")



