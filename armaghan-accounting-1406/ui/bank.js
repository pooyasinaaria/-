'use strict';
forms.money=()=>opt('action','جهت',['پرداخت','دریافت'])+party()+amt()+acc()+method();
forms.transfer=()=>acc()+sel('to','حساب مقصد',meta.accounts)+amt();
forms.cheque=()=>ref('چک',meta.checks)+opt('action','اقدام',['پاس','برگشت','ابطال','واگذاری'])+party();
forms.allocate=()=>ref('وجه تخصیص‌نیافته',meta.flows);
forms.account=()=>input('name','عنوان حساب')+input('owner','مالک')+input('bank','بانک')+opt('category','نوع',['رسمی شرکت','کارت مجاز','صندوق','تنخواه','سایر'])+input('opening','افتتاحیه • ریال');

function partyKey(v){
 return String(v||'').replace(/[\s‌ـ]/g,'').replaceAll('ي','ی').replaceAll('ك','ک').toLowerCase()
}
function eligible(){
 const v=fields($('#mainFields'))
 let [name,sign]=editing==='allocate'?(meta.credits[v.ref]||[]):[v.party,v.action==='دریافت'?1:-1]
 if(editing==='cheque'&&v.action!=='واگذاری')return []
 if(!partyKey(name))return []
 return meta.obligations.filter(a=>partyKey(a.party)===partyKey(name)&&a.sign===sign&&a.date<=digits(v.date)).map(a=>[a.id,a.text])
}
function suggestions(){
 const v=fields($('#mainFields')),items=eligible()
 const contracts=editing==='money'?meta.investors.filter(a=>partyKey(a[1])===partyKey(v.party)):[]
 const info=editing==='cheque'?meta.chequeInfo[v.ref]:null
 $('#suggest').innerHTML=(info?btn('مشخصات چک '+info.no,'showcheck',info.id):'')+
 (items.length?'<p>تعهدهای باز • تخصیص اختیاری است</p>'+items.map(([id,s])=>btn(s,'pick',id)).join(''):'<p>برای تخصیص، طرف و جهت مرتبط را انتخاب کنید. بدون انتخاب، وجه به حساب کلی طرف می‌رود.</p>')+
 contracts.map(([id,name,start,principal])=>btn('گردش قرارداد '+start+' • مانده اصل '+fa(principal),'investref',id)).join('')
 all('#alloc select').forEach(el=>{
   const current=el.value,prior=el.selectedOptions[0]?.textContent
   el.replaceChildren(new Option('انتخاب کنید',''))
   for(const [id,title] of items)el.add(new Option(title,id))
   if(current&&!items.some(([id])=>id===current))el.add(new Option('ناسازگار • '+prior,current))
   el.value=current
 })
}
function checkDetails(id){
 const c=meta.chequeInfo[id]
 if(!c)return showError(Error('اطلاعات چک تغییر کرده است. صفحه را دوباره باز کنید.'))
 const values=[['طرف',c.party],['جهت',c.sign===1?'دریافتنی':'پرداختنی'],['حساب',c.accountName],['بانک',c.bank],['صدور',c.issued],['سررسید',c.due],['مبلغ ریال',c.amount],['وضعیت',c.state],['واگذاری',c.assignedOn],['آخرین تغییر',c.changed],['پیگیری',c.tracking]]
 modal('<h2>چک '+esc(c.no)+'</h2><div class="effects">'+values.map(([label,v])=>'<div>'+label+'<strong>'+esc(fa(v||'—'))+'</strong></div>').join('')+'</div>')
}
