import os
menu=["1 - sabt team","2 - result","3 - tabel","4 - search","5 - exit"]
a=0
tteam=[]
wwin=[]
llose=[]
ddraw=[]
gzadeh=[]
gkhorde=[]
ggame=[]
ppoint=[]
if os.path.exists("league.txt"):
    f=open("league.txt","r",encoding="utf-8")
    for line in f:
        line=line.strip()
        if line!="":
            p=line.split(",")
            tteam.append(p[0])
            wwin.append(int(p[1]))
            llose.append(int(p[2]))
            ddraw.append(int(p[3]))
            ggame.append(int(p[4]))
            gzadeh.append(int(p[5]))
            gkhorde.append(int(p[6]))
            ppoint.append(int(p[7]))
    f.close()
while a!=5:
    for i in menu:
        print(i)
    a=int(input("enter yor choice  :"))

# enter 1:

    if a==1:
        team=input(" enter name :")
        result4=False
        for i in tteam:
            if team==i:
                result4=True

        if result4==False:
                game=int(input("enter game  :"))
                win=int(input("enter win  :"))
                draw=int(input("enter   draw   :"))
                golzadeh=int(input("enter gol zadeh  :"))
                golkhorde=int(input(" enter gol khordeh  :"))
                lose=game-win-draw
                point=(win*3)+(draw*1)

                tteam.append(team)
                gzadeh.append(golzadeh)
                gkhorde.append(golkhorde)
                ggame.append(game)
                wwin.append(win)
                llose.append(lose)
                ppoint.append(point)
                ddraw.append(draw)
                os.system("cls")
                print(" team sabt shod ")
        else:
            os.system("cls")
            print(" team  tekrari ")

# enter  2 :

    elif a==2:
        match1=input("enter team 1 :")
        goal1=int(input(" goal ? :"))
        match2=input("enter team 2  :")
        goal2=int(input(" goal ?  :"))
        if match2!=match1 and goal1>=0 and goal2>=0:
            result1=-1
            result2=-1
            for i in range(len(tteam)):
                if tteam[i]==match1:
                    result1=i
                elif tteam[i]==match2:
                    result2=i
            if result1>-1 and result2>-1:
                if goal1>goal2:
                    os.system("cls")
                    print(" winner  :" , match1)
                    wwin[result1]+=1
                    llose[result2]+=1
                    ggame[result1]+=1
                    ggame[result2]+=1
                    ppoint[result1]+=3
                    gzadeh[result1]+=goal1
                    gkhorde[result1]+=goal2
                    gzadeh[result2]+=goal2
                    gkhorde[result2]+=goal1
                elif goal1<goal2:
                    os.system("cls")
                    print(" winner  :" , match2)
                    wwin[result2]+=1
                    llose[result1]+=1
                    ggame[result1]+=1
                    ggame[result2]+=1
                    ppoint[result2]+=3
                    gzadeh[result1]+=goal1
                    gkhorde[result1]+=goal2
                    gzadeh[result2]+=goal2
                    gkhorde[result2]+=goal1
                else:
                    ddraw[result1]+=1
                    ddraw[result2]+=1
                    ggame[result1]+=1
                    ggame[result2]+=1
                    ppoint[result1]+=1
                    ppoint[result2]+=1
                    gzadeh[result1]+=goal1
                    gkhorde[result1]+=goal2
                    gzadeh[result2]+=goal2
                    gkhorde[result2]+=goal1
                    os.system("cls")
                    print(" draw  :")
            else:
                os.system("cls")
                print(" team not found ")
        else:
            print("wrong data ")




# enter 3 :
    
    elif a==3:
        print("team",11*" ","win",12*" ","lose",11*" ","draw",11*" ","game",11*" ","golza",10*" ","golkh",10*" ","point")
        for j in range(len(ppoint)-1):
            for i in range(len(ppoint)-1-j):
                if ppoint[i]<ppoint[i+1]:
                    h=ppoint[i]
                    ppoint[i]=ppoint[i+1]
                    ppoint[i+1]=h

                    h=tteam[i]
                    tteam[i]=tteam[i+1]
                    tteam[i+1]=h

                    h=wwin[i]
                    wwin[i]=wwin[i+1]
                    wwin[i+1]=h

                    h=llose[i]
                    llose[i]=llose[i+1]
                    llose[i+1]=h

                    h=ddraw[i]
                    ddraw[i]=ddraw[i+1]
                    ddraw[i+1]=h

                    h=gzadeh[i]
                    gzadeh[i]=gzadeh[i+1]
                    gzadeh[i+1]=h

                    h=gkhorde[i]
                    gkhorde[i]=gkhorde[i+1]
                    gkhorde[i+1]=h

                    h=ggame[i]
                    ggame[i]=ggame[i+1]
                    ggame[i+1]=h

        for j in range(len(tteam)):
            print(tteam[j],(15-(len(tteam[j])))*" ",wwin[j],(15-(len(str(wwin[j]))))*" ",llose[j],(15-(len(str(llose[j]))))*" ",ddraw[j],(15-(len(str(ddraw[j]))))*" ",ggame[j],(15-(len(str(ggame[j]))))*" ",gzadeh[j],(15-(len(str(gzadeh[j]))))*" ",gkhorde[j],(15-(len(str(gkhorde[j]))))*" ",ppoint[j])

# enter 4 :
    
    elif a==4:
        name=input("enter your team  :")
        result3=-1
        for j in range(len(tteam)):
            if tteam[j]==name:
                result3=j
        if result3>-1:
            os.system("cls")
            print("team = ",tteam[result3],"\n","win =",wwin[result3],"\n","lose = ",llose[result3],"\n","draw =",ddraw[result3],"\n","game = ",ggame[result3],"\n","gol zadeh =",gzadeh[result3],"\n","gol khordeh = ",gkhorde[result3],"\n","point =",ppoint[result3])    
        else:
            os.system("cls")
            print("team  not found")

f=open("league.txt","w",encoding="utf-8")
for i in range(len(tteam)):
    f.write(tteam[i]+","+str(wwin[i])+","+str(llose[i])+","+str(ddraw[i])+","+str(ggame[i])+","+str(gzadeh[i])+","+str(gkhorde[i])+","+str(ppoint[i])+"\n")
f.close()

os.system("cls")
print(" good luck ")




