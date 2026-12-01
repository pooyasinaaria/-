#رمز ورود بگیرید..حداقل 8 حرف.....حرف بزرگ..حرف کوچک...یک رقم...پیام جدا...تا درست بشود...رمز قوی


password=input("enter pass   :")

result_u=False
result_l=False
if len(password)>=8:
    for i in password:
        if i==i.isupper:
            result_u=True
    if result_u==False:
        print("no upper")
    for i in password:
        if i==i.lower:
            result_l=True
    if result_l==False:
        print("no lower")
else:
    print("zire 8 ")
    


