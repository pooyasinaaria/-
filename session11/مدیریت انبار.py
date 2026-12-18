kala=[]
count=[]

pay=[]

selll=0

menu=["1- buy ","2- sell ","3- search","4- all product","0- exit"]

x=-1
while x!=0:
    for i in menu:
        print(i)
    x=int(input("enter choice  :"))
    
#--------------------------------------------------------------------
    # enter product
    if x==1:
        k=input("enter your product name : ")
        c=int(input("enter your product count  :"))
        p=int(input("enter pay   :"))
        if c>=0 and p>=0:
    # repeat
            if k not in kala:
                kala.append(k)
                count.append(c)
                pay.append((p*c))
            else:
                for i in range(len(kala)):
                    if kala[i]==k:
                        count[i]+=c
                        pay[i]+=(p*c)
        else:
            print(" tedad ya pay manfi ast . darsorat niaz be hazf gozineh sell ro bezanid")
 # -----------------------------------------------------------------------------------------------------------       
    elif x==2:
        for i in range(len(kala)):
            print(kala[i],"//  ",count[i])
        d=input("enter product name for sell   :")

        if d not in kala:
            print("kala mojod nist")
        else:
            b=int(input("count for buy  :"))
            p=int(input("enter pay   :"))
            if b>0 and p>0:
                for i in range(len(kala)):
                    if kala[i]==d:
                        if b<count[i]:
                            print(" sure  ?",kala[i],"// mojodi :",b,"// ba pay =",(p*b))
                            y=input("y or n ?")
                            if y=="y":
                                selll+=(pay[i]/count[i])*b
                                pay[i]=pay[i]-((pay[i]/count[i])*b)
                                count[i]=count[i]-b
                            else:
                                print("ok")

                        elif b==count[i]:
                            print(" sure  ?",kala[i],"// mojodi :",b)
                            y=input("y or n ?")
                            if y=="y":
                                selll+=p*b
                                kala.pop(i)
                                count.pop(i)
                                pay.pop(i)
                                
                            else:
                                print("ok")

                        else:
                            print(" bish az mojodi ")
            else:
                print("nemishe ")
 # -------------------------------------------------------------------------------------------------------               
                    



    elif x==3:
        s=input("enter product name for search    :")
        if s in kala:
            for i in range(len(kala)):
                if kala[i]==s:
                    print("kala  :",kala[i],"count   :",count[i],"///  mojodi is  :",pay)
        else:
            print(" kala mojod nist ")

#----------------------------------------------------------------------------------------------------------
    elif x==4:
        for i in range(len(kala)):
            print(kala[i],"// ",count[i])
        print('mojodi anbar  = ',sum(pay))

        print("sell  is   =",selll)

#------------------------------------------------------------------------------------------------------
    elif x==0:
        pass

    else:
        print("gozineh   eshtebah ")