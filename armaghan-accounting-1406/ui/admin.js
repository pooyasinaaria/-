'use strict';
forms.open=()=>opt('action','مانده',['طلب','بدهی','انبار','FH','چک دریافتنی','چک پرداختنی','سرمایه'])+input('source','مرجع ردیف آرشیو • اختیاری')+opt('scale','واحد مبلغ در منبع',['ریال','تومان'])+party()+amt()+item()+count()+input('unit','واحد')+acc()+input('number','شماره چک')+input('due','سررسید')+input('end','پایان قرارداد')+input('rate','درصد ماهانه')+input('interest','سود معوق');
forms.void=()=>input('ref','شناسه سند')+input('reason','دلیل درخواست');
