
avg=[15,10,14,17,20,16]


for i in range(len(avg)):   
        for j in range(len(avg)-1-i):
            print(j)
            if avg[j]<avg[j+1]:
                p=avg[j]
                avg[j]=avg[j+1]
                avg[j+1]=p
                print(avg)