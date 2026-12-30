'use strict';
forms.sale=()=>party()+opt('mode','تحویل',['تحویل شده','تحویل بعدی'])+input('code','کد پروژه • خودکار')+input('category','گروه فروش');
forms.associate=()=>ref('پرونده',meta.fh)+sel('project','پروژه واقعی',meta.projects)+amt();
forms.fh=()=>party()+input('code','کد پرونده دوره‌ای')+opt('action','ماهیت',['کالا','خدمت','نقد','کارت هدیه','امانت وجه'])+amt()+item()+count()+acc();
