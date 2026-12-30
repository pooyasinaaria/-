'use strict';
forms.invest=()=>party()+input('rate','درصد ثابت ماهانه')+input('end','پایان شمسی')+tick('defer','دریافت اصل در آینده')+opt('plan','برنامه',['ماهانه','پایان دوره','ترکیبی'])+amt()+acc()+method();
forms.investment=()=>ref('قرارداد',meta.contracts)+opt('action','نوع',['اصل ورودی','بازپرداخت اصل','سود'])+amt()+acc()+method();
