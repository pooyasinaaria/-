'use strict';
forms.money=()=>opt('action','جهت',['پرداخت','دریافت'])+party()+amt()+acc()+method();
forms.transfer=()=>acc()+sel('to','حساب مقصد',meta.accounts)+amt();
forms.cheque=()=>ref('چک',meta.checks)+opt('action','اقدام',['پاس','برگشت','ابطال','واگذاری'])+party();
forms.allocate=()=>ref('وجه تخصیص‌نیافته',meta.flows);
forms.account=()=>input('name','عنوان حساب')+input('owner','مالک')+input('bank','بانک')+opt('category','نوع',['رسمی شرکت','کارت مجاز','صندوق','تنخواه','سایر'])+input('opening','افتتاحیه • ریال');
