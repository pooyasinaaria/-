import os

# list
point=[]
avg=[]


#   def sum
def jam(lis):
    a=0
    for i in lis:
        a+=i
    return a


#  def avg
def avj(lis):
    av=jam(lis)/len(lis)
    return av


# max
def mix():
    for i in range(len(avg)-1):
        for j in range(len(avg)-1-i):
            if avg[j]<avg[j+1]:
                p=avg[j]
                avg[j]=avg[j+1]
                avg[j+1]=p

                p=point[j]
                point[j]=point[j+1]
                point[j+1]=p




for j in range(0,4):
    lst=[]
    print('next student')
    for i in range(0,3):
        x=int(input('enter  number   :'))
        lst.append(x)
    point.append(lst)
    avg.append(avj(point[j]))
    os.system('cls')
    


print('number list  is  :','\n',point,sep="")
print('avg   is   :','\n',avg,sep="")
mix()
print('max avg  is :',avg[0],'/////////////','student   is   :',point[0] )
print('min avg  is :',avg[3],'/////////////','student   is   :',point[3] )
print()
