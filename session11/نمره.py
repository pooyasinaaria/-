import os
point=[]
sum_=0
po=0
ne=0
ze=0

for i in range(0,10):
    number=int(input("enter number   :"))
    point.append(number)
    sum_+=number
    if number>0:
        po+=1
    elif number<0:
        ne+=1
    else:
        ze+=1
os.system("cls")
print( "sum is  :",sum_,"\n","po is :",po,"\n","ne is :",ne,"\n","zero is  :",ze)

# search

number=int(input("enter number for  search  :"))
count=0
if number in point:
    print(" yes ")
    for i in point:
        if number==i:
            count+=1
    print(" tedad : ",count)
else:
    print("not found ")


#reverse
point2=[]
for i in range(len(point)-1,-1,-1):
    point2.append(point[i])
print(point,"\n",point2)

point3=[]
point4=[]
for i in point:
    if i not in point3:
        point3.append(i)
    else:
        point4.append(i)
        
print(point3)
print("tedad tekrari  :",len(point4))



