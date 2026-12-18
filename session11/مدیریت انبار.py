kala=[]
count=[]

menu=["1- buy ","2- sell ","3- search","4- all product","0- exit"]

x=-1
while x!=0:
    for i in menu:
        print(i)
    x=int(input("enter choice  :"))

    # enter product
    if x==1:
        k=input("enter your product name : ")
        c=int(input("enter your product count  :"))
        if c>=0:
    # repeat
            if k not in kala:
                kala.append(k)
                count.append(c)
            else:
                for i in range(len(kala)):
                    if kala[i]==k:
                        count[i]+=c
        else:
            print(" tedad manfi ast . darsorat niaz be hazf gozineh sell ro bezanid")
        
    elif x==2:
        for i in range(len(kala)):
            print(kala[i],"//  ",count[i])
        d=input("enter product name for sell   :")

        if d not in kala:
            print("kala mojod nist")
        else:
            b=int(input("count for buy  :"))
            if b>0:
                for i in range(len(kala)):
                    if kala[i]==d:
                        if b<count[i]:
                            print(" sure  ?",kala[i],"// mojodi :",b)
                            y=input("y or n ?")
                            if y=="y":
                                count[i]=count[i]-b
                            else:
                                print("ok")

                        elif b==count[i]:
                            print(" sure  ?",kala[i],"// mojodi :",b)
                            y=input("y or n ?")
                            if y=="y":
                                kala.pop(i)
                                count.pop(i)
                            else:
                                print("ok")

                        else:
                            print(" bish az mojodi ")
            else:
                print("nemishe ")
                
                    



    elif x==3:
        s=input("enter product name for search    :")
        if s in kala:
            for i in range(len(kala)):
                if kala[i]==s:
                    print("kala  :",kala[i],"count   :",count[i])
        else:
            print(" kala mojod nist ")


    elif x==4:
        for i in range(len(kala)):
            print(kala[i],"// ",count[i])


    elif x==0:
        pass

    else:
        print("gozineh   eshtebah ")