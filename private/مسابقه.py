import os
game_number=0
menu=["1 - sign up","2 - play","3 - game table","4 - search","5 - delete","6 - exit"]
namel=[]
agel=[]
winl=[]
losl=[]
pointl=[]
z=-1
while z!=6:
    for i in menu:
        print(i)
    z=int(input(" chose :"))

#select 1

    if z==1:
        name=input("enter your name :")
        age=int(input("enter your age  :"))
        win=int(input("enter your win  :"))
        los=int(input("enter your lose:  "))
        point=win*3
        if name not in namel:
            namel.append(name)
            agel.append(age)
            winl.append(win)
            losl.append(los)
            pointl.append(point)
            os.system("cls")
            print("your account is created  -  your point is  ",point)
        else:
            print(" player tekrari")

# select 2

    elif z==2:
        if len(namel)>=2:
            name0=input("enter name player 1 :")
            name0a=-1
            name2=input(" enter name player 2 :")
            name2a=-1
            if name0 in namel and name2 in namel:
                for i in range(len(namel)):
                    if namel[i]==name0:
                        name0a=i
                    elif namel[i]==name2:
                        name2a=i
                s=agel[name2a]-agel[name0a]
                if 3>=s>=-3:
                    result=True
                    player11=int(input("your number for play 1 :"))
                    os.system("cls")
                    player22=int(input("your number for play 2 :"))
                    os.system("cls")
                    game_number=int((player11+player22)/20)
                    while result:
                        player1=int(input("enter your number player 1 :"))
                        os.system("cls")
                        player2=int(input("enter your number player 2 :"))
                        os.system("cls")
                        print(" player 1 :",player1,"---","player 2 :",player2)
                        if player2==game_number:
                            print(" player 2 win .number is",player2)
                            winl[name2a]=winl[name2a]+1
                            pointl[name2a]=pointl[name2a]+3
                            losl[name0a]=losl[name0a]+1
                            result=False
                        elif player1==game_number:
                            print(" player 1 win .number is",player1)
                            winl[name0a]=winl[name0a]+1
                            pointl[name0a]=pointl[name0a]+3
                            losl[name2a]=losl[name2a]+1
                            result=False
                    
                    
                else:
                    os.system("cls")
                    print(" sharaet seni monaseb nist")
            else:
                os.system("cls")
                print(" player not found")
        else:
            os.system("cls")
            print(" tedad kafi nist")

# select 3
    elif z==3:
        for t in range(len(pointl)):
            for j in range(len(pointl)-(t+1)):
                if pointl[j]<pointl[j+1]:
                    m=pointl[j]
                    pointl[j]=pointl[j+1]
                    pointl[j+1]=m

                    m=namel[j]
                    namel[j]=namel[j+1]
                    namel[j+1]=m

                    m=winl[j]
                    winl[j]=winl[j+1]
                    winl[j+1]=m

                    m=losl[j]
                    losl[j]=losl[j+1]
                    losl[j+1]=m
        os.system("cls")
        print("name","  ","win","  ","los","  ","point")
        for i in range(len(namel)):
            print(namel[i],"    ",winl[i],"    ",losl[i],"    ",pointl[i])

# select 4:

    elif z==4:
        name=input("enter name :")
        result=-1
        for i in range(len(namel)):
            if namel[i]==name:
                result=i  
        if result!=-1:
            os.system("cls")
            print(" your data is :",namel[result],"win :",winl[result],"los :",losl[result],"point :",pointl[result])
        else:
            os.system("cls")
            print(" no player ")

# select 5 :
    elif z==5:
        name=input("enter name :")
        result=-1
        for i in range(len(namel)):
            if namel[i]==name:
                result=i  
        if result!=-1:
            os.system("cls")
            print(" player  ",namel[result]," deleted")
            namel.pop(result)
            winl.pop(result)
            losl.pop(result)
            pointl.pop(result)
        else:
            os.system("cls")
            print(" player not found ")
os.system("cls")
print(" bye  bye ")

        


