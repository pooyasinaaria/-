import os
point=[]
list=["1- enter point","2- delet point","0- exit"]
list_15=[]
x=-1
while x!=0:
    for i in list:
        print(i)
    
    x=int(input("enter your choice  :"))
    if x==1:
        print("bala 15  :   ",len(list_15))
        number=float(input("enter your number  :"))
        point.append(number)
        if number>=15:
            list_15.append(number)

    elif x==2:
        print("bala 15  :   ",len(list_15))
        number=float(input("enter your number for delet  :"))
        if number in point:
            point.remove(number)
            print("delet shode")
        else:
            print ("not found")

    avg=(sum(point)/len(point))

    print("avg  is : ",avg)

    print('max number is  :',max(point))


    



print('bye bye')
        

