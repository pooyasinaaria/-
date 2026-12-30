'use strict';
forms.out=()=>opt('action','نوع خروج',['مصرف شرکت','هدیه','امانی','نمونه','در انتظار','داخلی'])+item()+count()+party()+input('amount','فروش داخلی • پیش‌فرض FIFO');
forms.resolve=()=>ref('خروج اولیه',meta.holds)+opt('action','تعیین تکلیف',['بازگشت','مصرف شرکت','هدیه','نمونه','داخلی'])+count()+party()+input('amount','مبلغ داخلی');
forms.sku=()=>input('name','نام کالا')+input('unit','واحد','عدد')+input('legacy','کد قبلی • اختیاری');
forms.return=()=>ref('ردیف خرید یا فروش',meta.lines)+input('lot','شناسه ورود • برای تحویل مرحله‌ای')+count()+input('reason','دلیل درخواست');
