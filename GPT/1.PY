price = [450, 120, 780, 350, 90, 620]

def mix(a):
    min=a[0]
    max=a[0]
    for i in range(len(a)-1):
        if a[i+1]>max:
            max=a[i+1]
        if a[i+1]<min:
            min=a[i+1]
    ekh=max-min
    return max,min,ekh

print(mix(price))
test = [10, 50, 20]
print(mix(test))


