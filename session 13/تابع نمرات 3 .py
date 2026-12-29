import os

point=[]
name=[]
avg=[]

# def sum :
def jam(a):
    q=0
    for i in a:
        q+=i
    return q

# def aveg :
def avj(b):
    c=jam(b)/len(b)
    return c


# def min v max :
def mix(a):
    mx=a[0]
    mn=a[0]
    mxi=0
    mni=0
    for i in range(len(a)):
        if a[i]>mx:
            mx=a[i]
            mxi=i
        if a[i]<mn:
            mn=a[i]
            mni=i
    return mx,mn,mxi,mni


    



for i in range(0,2):
    x=input('enter name of student    :')
    name.append(x)
    lst=[]
    for j in range(0,3):
        x=int(input('enter number   :'))
        lst.append(x)

    point.append(lst)
    avg.append(avj(lst))

print('list number iiis :',point)
print('avg is   :',avg)
maxi,mini,maxii,minii=mix(avg)
print('max is   :',maxi,'student  is   :',name[maxii])
print('min   is   :',mini,'student  is   :',name[minii])


