import os
menu=["1 - new","2- show student","3 - search","4 - remove","5 - exit"]
name_l=[]
age_l=[]
score_l=[]
x=0
while x!=5:
    for i in menu:
        print(i)
    x=int(input("enter your choice  :"))
# select  1
    if x==1:
        name=input("enter name : ")
        age=int(input("enter age  :"))
        score=float(input("enter your score  :"))
#  ثبت در لیست دانش اموزان
        name_l.append(name)
        age_l.append(age)
        score_l.append(score)
        os.system("cls")
        print(" student  added")

# select 2
    elif x==2:
        show=[]
        for i in range(len(score_l)):
            if score_l[i]>=15:
                show.append(i)
        if show:
            os.system("cls")
            for j in show:
                print("name :",name_l[j],"   ","age :",age_l[j],"  ","score  :",score_l[j])
        else:
            os.system("cls")
            print(" student not found  15")
# select 3

    elif x==3:
        name=input("enter your name :")
        result=-1
        for i in range(len(name_l)):
            if name_l[i]==name:
                result=i
        if result!=-1:
            os.system("cls")
            print(" your name is  ",name_l[result],"  ","your age is  ",age_l[result],"  ","your score is  ",score_l[result])
        else:
            os.system("cls")
            print(" not found your name")

# select  4

    elif x==4:
        name=input("enter your name :")
        result=-1
        for i in range(len(name_l)):
            if name_l[i]==name:
                result=i
        if result!=-1:
            os.system("cls")
            print(" student name ",name_l[result],"is remove   done")
            name_l.pop(result)
            age_l.pop(result)
            score_l.pop(result)
        else:
            os.system("cls")
            print(" not found your name")

 # select 5 

    elif x==5:
        pass
os.system("cls")
print(" bye bye")
