import os


data=input("enter your data  :")
secret=int(input("enter your secret number  :"))

data_l=[]
secret_l=[]
a_l=[]
alphabet=["a","b","c","d","e","f","g","h","i","j","k","l","m","n","o","p","q","r","s","t","u","v","w","x","y","z"]
a=""

for i in data:
    r=0
    for j in range(len(alphabet)):
        if i==alphabet[j]:
            r=1
            if j+secret>25:
                z=secret-((secret//26)*26)
                b=25-j
                v=z-b-1
                a+=alphabet[v]
            else:
                v=j+secret
                a+=alphabet[v]
                
    if i==" " and r==0:
            a+=" "
os.system("cls")
a_l.append(a)
data_l.append(data)
secret_l.append(secret)
print(" ramz =",a)
n=-1
while n!=0:
     
    data2=int(input(" dar sorat niaz ba add ramz ra baz konid  :"))


    if data2==secret:
        print(" data  =",data)
        n=0
    else:
        print("wrong")

