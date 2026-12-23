import os

# list
point=[]
menu=['1- enter student','2- delete student','3- edit point of student','4- list of student','0- exit']
book=['riazi','physic','shimi','farsi','zist']
student=[]
avg=[]


#Avg
def avgg(a,b):
    z=a/b
    return z


# def save
def save():
    sum_=0
    count=0
    point_list=[]
    name=input('enter name of student  :')
    student.append(name)
    for i in range(len(book)):
        p=float(input('enter point of '+book[i]+'  :'))
        point_list.append(p)
        sum_+=p
        count+=1
    point.append(point_list)
    avg.append(avgg(sum_,count))
    return name

# def delete
def delete():
    for i in student:
        print(i)
    n=input('which one   ?')
    os.system("cls")
    if n not in student:
        print(' not found ')
    else:
        for i in range(len(student)):
            if student[i]==n:
                student.pop(i)
                avg.pop(i)
                point.pop(i)
                print('student deleted ')
                break

def edit():
    for i in student:
        print(i)
    c=input('which one   ? ')
    if c in student:
        for i in range(len(student)):
            if student[i]==c:
                for j in point[i]:
                    print(j)
                v=int(input('whicj number   :'))
                if v in point[i]:
                    vv=int(input('edit number  is   :'))
                    for j in range(len(point[i])):
                        if point[i][j]==v:
                            point[i][j]=vv
                            avg[i]=avgg(sum(point[i]),len(point[i]))
                            break
                else:
                    print('not found ')
    else:
        print('not found  ')

#def  list
def list():
    print('name',15*" ",'avg')
    for i in range(len(student)):
        print(student[i],(19-len(student[i]))*" ",avg[i])
        


    








x=-1
while x!=0:
    for i in menu:
        print(i)
    x=int(input("enter choice  :"))
    os.system('cls')

#  save
    if x==1:
        name=save()
        print(name," is add ")
        input()

# delete
    elif x==2:
        delete()
        input()

# edit
    elif x==3:
        edit()
        input()

# list
    elif x==4:
        list()
        input()

        
        


