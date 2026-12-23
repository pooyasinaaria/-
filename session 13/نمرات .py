import os
students = []

for i in range(0,5):
    numbers = []
    print("next students : ")
    for j in range(0,6):
        number = int(input("enter number : "))
        numbers.append(number)
    students.append(numbers)

print(students)
input()
os.system("cls")
'''
avg = []
max = 0
min = 20
max_index = 0
min_index = 0
index = -1
for i in students :
    index += 1
    sum = 0
    count = 0
    for j in i :
        sum += j
        count += 1
        number = sum / count
        avg.append(number)
if min > number :
    min = number
    min_index = index
if max < number :
    max = number
    max_index = index

print("max : ", max , "   |  student :  ", max_index)
print("min : ", min , "   |  student :  ", min_index)'''