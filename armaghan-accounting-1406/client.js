'use strict';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)], body=$('#body'), err=$('#err');
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const btn=(s,k,v='',cl='')=>'<button type="button" class="'+cl+'" data-'+k+'="'+esc(v)+'">'+esc(s)+'</button>';
const panel=s=>'<section class="panel">'+s+'</section>', row=s=>'<div class="row">'+s+'</div>';
const fa=n=>typeof n==='number'?n.toLocaleString('fa-IR'):n??'نامشخص';
const today=(date=new Date())=>new Intl.DateTimeFormat('fa-IR-u-ca-persian-nu-latn',{year:'numeric',month:'2-digit',day:'2-digit'}).format(date);
const digits=s=>String(s).replace(/[۰-۹]/g,c=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[,٬]/g,'');
const menus={home:'خانه',new:'ثبت عملیات',docs:'اسناد و سوابق',inventory:'انبار',cash:'نقدینگی و چک‌ها',people:'اشخاص',projects:'پروژه‌ها',fh:'پرونده‌های FH',invest:'سرمایه‌گذاری',report:'گزارش مدیریت',archive:'انتقال مانده‌ها',settings:'تنظیمات و پشتیبان'};
const kinds={buy:'خرید',sale:'فروش',out:'خروج انبار',fh:'عملیات FH',money:'دریافت یا پرداخت',transfer:'انتقال وجه',allocate:'تخصیص اعتبار',cheque:'وضعیت چک',price:'تکمیل فاکتور خرید',delivery:'تحویل کالا',resolve:'تعیین تکلیف امانی',invest:'قرارداد سرمایه‌گذاری',investment:'گردش قرارداد',extra:'اطلاعات تکمیلی سپیدار',party:'تعریف شخص',sku:'تعریف کالا',account:'تعریف حساب',open:'افتتاحیه',return:'درخواست برگشت',void:'درخواست ابطال'};
let meta,current,range={start:today().slice(0,4)+'/01/01',end:today(),term:''},result,request,editing,busy=false,pages={};
function showError(e){err.textContent=e.message||String(e)}
async function api(action,data={}){
 const r=await fetch('/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,data})});
 if(action==='excel'&&r.ok)return r.blob();
 const x=await r.json();if(!r.ok){if(r.status===401)location.reload();throw Error(x.error)}return x
}
function input(name,label,val='',list='',attr=''){return '<label>'+label+'<input autocomplete="off" name="'+name+'" value="'+esc(val)+'" '+(list?' list="'+list+'"':'')+' '+attr+'></label>'}
function sel(name,label,options,val='',blank=true){
 return '<label>'+label+'<select name="'+name+'">'+(blank?'<option value="">انتخاب کنید</option>':'')+options.map(o=>{let [v,t]=Array.isArray(o)?o:[o,o];return '<option value="'+esc(v)+'" '+(val===v?'selected':'')+'>'+esc(t)+'</option>'}).join('')+'</select></label>'
}
const opt=(k,s,a)=>sel(k,s,a,'',false), party=()=>input('party','طرف حساب','','people'), acc=()=>sel('account','حساب واقعی',meta.accounts), amt=()=>input('amount','مبلغ • ریال'), item=()=>input('name','کالا / خدمت','','goods'), count=()=>input('qty','تعداد'), tick=(k,s)=>'<label class="check"><input type=checkbox name="'+k+'" value="yes">'+s+'</label>';
const method=()=>opt('method','روش',['بانک','نقد','کارت','چک','ضمانت'])+'<div class="row cheque" hidden>'+input('number','شماره چک')+input('due','سررسید شمسی')+'</div>';
const ref=(title,items)=>sel('ref',title,items), details=(s,html)=>'<details><summary>'+s+'</summary>'+html+'</details>';
function lists(){return '<datalist id=goods>'+meta.products.map(a=>'<option value="'+esc(a.name)+'">'+esc(a.code)+'</option>').join('')+'</datalist><datalist id=people>'+meta.people.map(p=>'<option value="'+esc(p)+'"></option>').join('')+'</datalist>'}
function controls(k){
 switch(k){
 case 'buy':case 'sale':return party()+opt('mode','تحویل',k==='buy'?['تحویل شده','در انتظار فاکتور','تحویل بعدی']:['تحویل شده','تحویل بعدی'])+(k==='sale'?input('code','کد پروژه • خودکار')+input('category','گروه فروش'):'');
 case 'price':return party();
 case 'out':return opt('action','نوع خروج',['مصرف شرکت','هدیه','امانی','نمونه','در انتظار','داخلی'])+item()+count()+party()+input('amount','فروش داخلی • پیش‌فرض FIFO');
 case 'resolve':return ref('خروج اولیه',meta.holds)+opt('action','تعیین تکلیف',['بازگشت','مصرف شرکت','هدیه','نمونه','داخلی'])+count()+party()+input('amount','مبلغ داخلی');
 case 'fh':return party()+input('code','کد پرونده دوره‌ای')+opt('action','ماهیت',['کالا','خدمت','نقد','کارت هدیه','امانت وجه'])+amt()+item()+count()+acc();
 case 'money':return opt('action','جهت',['پرداخت','دریافت'])+party()+amt()+acc()+method();
 case 'transfer':return acc()+sel('to','حساب مقصد',meta.accounts)+amt();
 case 'allocate':return ref('وجه تخصیص‌نیافته',meta.flows);
 case 'cheque':return ref('چک',meta.checks)+opt('action','اقدام',['پاس','برگشت','ابطال','واگذاری'])+party();
 case 'invest':return party()+input('rate','درصد ثابت ماهانه')+input('end','پایان شمسی')+opt('plan','برنامه',['ماهانه','پایان دوره','ترکیبی'])+amt()+acc()+method();
 case 'investment':return ref('قرارداد',meta.contracts)+opt('action','نوع',['اصل ورودی','بازپرداخت اصل','سود'])+amt()+acc()+method();
 case 'extra':return input('name','سرفصل','','heads')+'<datalist id=heads>'+['حقوق','بیمه','هزینه عملیاتی','حمل','آبدارخانه','اجاره','کارمزد','سود وام','دارایی ثابت','رهن','جاری شرکا','حقوق معوق','مالیات معوق','مانده وام'].map(s=>'<option>'+s+'</option>').join('')+'</datalist>'+opt('action','مبنا',['دوره‌ای','تجمعی','وضعیت مالی'])+amt();
 case 'account':return input('name','عنوان حساب')+input('owner','مالک')+input('bank','بانک')+opt('category','نوع',['رسمی شرکت','کارت مجاز','صندوق','تنخواه','سایر'])+input('opening','افتتاحیه • ریال');
 case 'sku':return input('name','نام کالا')+input('unit','واحد','عدد')+input('legacy','کد قبلی • اختیاری');
 case 'party':return party()+input('category','نقش‌ها');
 case 'open':return opt('action','مانده',['طلب','بدهی','انبار','FH','چک دریافتنی','چک پرداختنی','سرمایه'])+input('source','مرجع ردیف آرشیو • اختیاری')+opt('scale','واحد مبلغ در منبع',['ریال','تومان'])+party()+amt()+item()+count()+input('unit','واحد')+acc()+input('number','شماره چک')+input('due','سررسید')+input('end','پایان قرارداد')+input('rate','درصد ماهانه')+input('interest','سود معوق');
 case 'return':return ref('ردیف خرید یا فروش',meta.lines)+input('lot','شناسه ورود • برای تحویل مرحله‌ای')+count()+input('reason','دلیل درخواست');
 case 'void':return input('ref','شناسه سند')+input('reason','دلیل درخواست');
 default:return ''
 }
}
function add(group,k,v={}){
 let s='';
 if(group==='lines'){
  s=(k==='price'?ref('ورود بدون بها',meta.lots):k==='delivery'?ref('ردیف سند',meta.lines):item()+input('unit','واحد'))+count();
  if(k!=='delivery')s+=input('price','فی ریال')+input('off','تخفیف')+'<div class=tax>'+input('tax','ارزش افزوده')+'</div>'+(k==='price'?'':tick('service','خدمت'))+(k==='buy'?sel('project','پروژه خدمت',meta.projects):'')+(['price','buy'].includes(k)?'<div class=tax>'+tick('nonrecover','مالیات غیرقابل بازیافت')+'</div>':'')+'<strong class=subtotal></strong>'
 }else if(group==='expenses')s=k==='return'?ref('تعهد مرتبط',meta.dues)+amt():party()+opt('type','هزینه',['کمیسیون','خدمات','سایر'])+input('note','عنوان')+amt()+input('rate','یا درصد')+opt('base','مبنا',['فروش خالص','مبلغ توافقی'])+input('basis','مبنای توافقی')+input('paid','پرداخت همزمان')+acc();
 else s=sel('target','سند باز',meta.dues)+amt();
 const target=$('#'+group);target.insertAdjacentHTML('beforeend','<div class="line row">'+s+btn('حذف','remove')+'</div>');fill(target.lastElementChild,v)
}
function fill(root,v){root.querySelectorAll('[name]').forEach(el=>{if(el.name in v){if(el.type==='checkbox')el.checked=!!v[el.name];else el.value=v[el.name]}})}
function fields(root){return Object.fromEntries([...root.querySelectorAll('[name]')].filter(e=>!e.disabled&&(e.type!=='checkbox'||e.checked)).map(e=>[e.name,e.value.trim()]))}
function data(){
 let x={...fields($('#mainFields')),kind:$('#kind select').value}
 for(let g of ['lines','expenses','alloc'])x[g]=all('#'+g+' .line').map(fields);
 for(let l of [x,...x.lines]){
 const p=meta.products.find(a=>a.name===l.name&&!a.id)
 if(p&&!l.service&&!l.legacy&&['buy','open','sku'].includes(x.kind))l.legacy=p.code
 }
 if($('#cash')&&fields($('#cash')).amount)x.cash=fields($('#cash'));
 return x
}
function editor(k='buy',v={}){
 request=crypto.randomUUID();editing=k;
 const manager=meta.role==='manager',types=Object.entries(kinds).filter(([t])=>manager||!['account','open'].includes(t));
 const lines=['buy','sale','price','delivery'].includes(k),paid=['buy','sale','price','fh','out','resolve'].includes(k)
 const group=(g,title)=>'<h3>'+title+'</h3><div id="'+g+'"></div>'+btn('＋ افزودن ردیف','add',g)
 body.innerHTML=lists()+'<form id=editor class=panel><div id=kind>'+sel('kind','عملیات',types,k,false)+'</div><div id=mainFields>'+row(input('date','تاریخ شمسی',today())+sel('formal','وضعیت',['رسمی','غیررسمی'])+controls(k))+row(input('note','شرح یا علت')+input('evidence','مرجع مدرک')+(['buy','price'].includes(k)?input('external','شماره فاکتور فروشنده • اختیاری'):''))+'</div>'+
 (lines?group('lines','اقلام')+'<div class=total id=total></div>':'')+
 (['sale','return'].includes(k)?details('هزینه‌های مستقیم و کمیسیون',group('expenses','تعهد اشخاص')):'')+
 (['money','allocate','cheque'].includes(k)?group('alloc','تخصیص به اسناد'):'')+
 (paid?details('جزئیات بیشتر • '+(k==='buy'||k==='price'?'پرداخت':'دریافت')+' همزمان اختیاری','<div class=row id=cash>'+amt()+acc()+method()+'</div>'):'')+
 '<div class=actions>'+btn('ذخیره پیش‌نویس','draft')+'<button class=primary>بازبینی و ثبت</button></div><p>مبلغ‌ها ریال‌اند. انبار اصلی پیش‌فرض است. تأیید نهایی نام‌های جدید را ایجاد می‌کند.</p></form>';
 fill($('#mainFields'),v);if(v.cash&&$('#cash'))fill($('#cash'),v.cash)
 if(lines&&!v.lines?.length)add('lines',k);
 for(let g of ['lines','expenses','alloc'])for(let l of v[g]||[])add(g,k,l)
 $('#kind select').onchange=e=>editor(e.target.value)
 $('#editor').onkeydown=e=>{if(e.key==='Enter'&&e.target.tagName==='INPUT'){e.preventDefault();let a=all('#editor input,#editor select').filter(el=>el.offsetWidth&&!el.disabled);a[a.indexOf(e.target)+1]?.focus()}}
 $('#editor').oninput=update;$('#editor').onchange=update;
 $('#editor').onsubmit=async e=>{e.preventDefault();try{let x=data(),ask=['void','return'].includes(k);
 let review=ask?{}:await api('review',x);
 let names=[x.party,...x.expenses.map(l=>l.party)].filter(n=>n&&!meta.people.includes(n));
 let goods=x.lines.filter(l=>!l.service&&l.name&&!meta.products.some(p=>p.name===l.name)).map(l=>l.name)
 modal('<h2>'+esc(kinds[k])+' • '+esc(x.date)+'</h2>'+((names.length||goods.length)?'<p class=alert>افزودن یا تطبیق نام‌های جدید • '+esc([...names,...goods].join('، '))+'</p>':'')+'<h3>'+esc(x.party||x.name||'')+'</h3>'+esc($('#total')?.textContent||'')+(review.left!=null?'<p>مانده سند '+fa(review.left)+'</p>':'')+pretty(x)+btn(ask?'ارسال برای مدیر':'تأیید و ثبت','commit','','primary'))
 }catch(e){showError(e)}};update()
}
function update(e){
 const f=$('#editor');if(!f)return
 if(e?.target.name==='name'&&e.target.closest('.line')){
 let a=meta.products.find(p=>p.name===e.target.value),u=e.target.closest('.line').querySelector('[name=unit]');if(a&&u)u.value=a.unit
 }
 const toggle=(el,hide)=>{el.hidden=hide;el.querySelectorAll('input,select').forEach(x=>x.disabled=hide)}
 all('.tax').forEach(el=>toggle(el,f.elements.formal.value!=='رسمی'||f.elements.mode?.value==='در انتظار فاکتور'))
 all('.cheque').forEach(el=>toggle(el,!['چک','ضمانت'].includes(el.previousElementSibling.querySelector('select').value)))
 let sum=0n,unknown=false
 all('#lines .line').forEach(el=>{
 let x=fields(el),out=el.querySelector('.subtotal');if(!out)return;
 try{if(!x.price||!x.qty)throw 1;let [a,b='']=digits(x.qty).split('.');if(b.length>3)throw 1;
 let net=(BigInt(a+b.padEnd(3,'0'))*BigInt(digits(x.price))+500n)/1000n-BigInt(digits(x.off||0))+BigInt(digits(x.tax||0))
 out.textContent=net.toLocaleString('fa-IR');sum+=net}catch{unknown=true;out.textContent='نامشخص'}
 })
 if($('#total'))$('#total').textContent=editing==='delivery'?'':'جمع • '+(unknown?'ناقص':sum.toLocaleString('fa-IR')+' ریال')
}

const labels={kind:'عملیات',party:'شخص',qty:'مقدار',rate:'درصد',price:'فی',off:'تخفیف',amount:'مبلغ',date:'تاریخ',formal:'وضعیت',tax:'مالیات',lines:'اقلام',expenses:'هزینه‌ها',alloc:'تخصیص',note:'توضیح',id:'شناسه',name:'نام',evidence:'مدرک',cash:'تسویه',ref:'مرجع',account:'حساب',unit:'واحد',mode:'تحویل',code:'کد',actor:'کاربر',reason:'دلیل',type:'نوع',method:'روش',seq:'شماره',external:'فاکتور',project:'پروژه',category:'گروه'}
function pretty(x){return '<pre>'+esc(JSON.stringify(x,(k,v)=>k==='_digest'||v===''||Array.isArray(v)&&!v.length?undefined:v,2).replace(/"([a-zA-Z]+)":/g,(_,k)=>(labels[k]||k)+' •').replace(/[{}"]/g,''))+'</pre>'}
function modal(s){$('#content').innerHTML=s;$('dialog').showModal()}
function grid(t,i){
 let p=pages[i]||0,n=t.rows.length,chunk=30;
 let rows=t.rows.slice(p*chunk,(p+1)*chunk)
 function cell(v,j){return '<td>'+((t.head[j]==='شناسه'&&current==='docs')?btn('مشاهده','doc',v):esc(kinds[v]||fa(v)))+'</td>'}
 return panel('<div class=title><h3>'+esc(t.head[0])+' • '+fa(n)+'</h3><div class=actions>'+btn('اکسل','export',i)+(p?btn('قبلی','page',i+':'+(p-1)):'')+((p+1)*chunk<n?btn('بعدی','page',i+':'+(p+1)):'')+'</div></div><div class=scroll><table><thead><tr>'+t.head.map(v=>'<th>'+esc(v)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(cell).join('')+'</tr>').join('')+'</tbody></table>'+(n?'':'<p>در این بازه موردی ثبت نشده است.</p>')+'</div>')
}
document.addEventListener('focusout',e=>{
 const x=e.target
 if(x.tagName==='INPUT'&&['price','off','tax','amount','paid'].includes(x.name)&&/^\d{1,18}$/.test(digits(x.value))&&!/[,٬]/.test(x.value))
 x.value=BigInt(digits(x.value)).toLocaleString('en-US')
})
function paint(){
 const c=result.chart||[]
 const bars=(j,title)=>{
 const num=r=>parseFloat(r[j])||0,max=Math.max(1,...c.map(r=>Math.abs(num(r))))
 return '<h3>'+title+'</h3><div class=bars>'+c.map(r=>'<b>'+esc(r[0])+'</b><div class=bar style="width:'+Math.abs(num(r))/max*95+'%;white-space:nowrap;'+(num(r)<0?'background:#b34848':'')+'">'+esc(fa(r[j]))+'</div>').join('')+'</div>'
 }
 $('#output').innerHTML=result.alerts.map(s=>'<p class=alert>'+esc(s)+'</p>').join('')+'<div class=cards>'+result.cards.map(([s,v])=>'<div class=card>'+esc(s)+'<strong>'+esc(fa(v))+'</strong></div>').join('')+'</div>'+
 (c.length?panel(bars(2,'فروش ماهانه پروژه‌ها • ریال')+'<details><summary>هزینه، سود، حاشیه و تعداد</summary>'+bars(3,'هزینه')+bars(4,'سود')+bars(5,'حاشیه')+bars(1,'تعداد پروژه')+'</details>'):'')+result.tables.map(grid).join('')
}
function tasks(){return meta.tasks.map(a=>'<details><summary>'+esc(a.action+' • '+a.actor+' • '+a.stamp.slice(0,10))+'</summary>'+pretty(JSON.parse(a.body))+(a.action==='درخواست'?btn('قبول','accept',a.id)+btn('رد','reject',a.id):btn('ادامه پیش‌نویس','resume',a.id))+'</details>').join('')}
async function navigate(k){
 err.textContent='';current=k;pages={};$('#heading').textContent=menus[k]
 $('nav').innerHTML=Object.entries(menus).filter(([id])=>meta.role==='manager'||!['archive','settings'].includes(id)).map(([id,s])=>btn(s,'go',id,id===k?'active':'')).join('')
 if(k==='new')return editor()
 const filter='<form class="row panel" id=filters>'+input('start','از تاریخ',range.start)+input('end','تا تاریخ',range.end)+input('term','جستجو در گزارش',range.term)+'<select id=period aria-label="بازه سریع"><option value="">بازه دلخواه</option><option value="7">هفت روز اخیر</option><option value="m">ماه جاری</option><option value="y">سال جاری</option></select><button class=primary>اعمال</button>'+btn('چاپ / PDF','print')+'</form>'
 let extra=k==='settings'?panel('<h2>پشتیبان محلی</h2><p>نسخه رمزدار به حساب فعلی ویندوز وابسته است. ارسال بیرونی غیرفعال است.</p>'+btn('پشتیبان جدید','backup')+btn('آزمون بازیابی جدا','restore')+'<form class=row id=user>'+input('name','نام حسابدار')+input('password','رمز اولیه','','','type=password minlength=12')+'<button>ایجاد حسابدار</button></form>'):''
 if(k==='home'||k==='docs')extra+=panel('<div class=actions>'+btn('ثبت خرید','create','buy','primary')+btn('ثبت فروش','create','sale')+btn('خروج انبار','create','out')+'</div>'+tasks())
 if(k==='archive')extra+=panel('پیش‌نمایش مستقل • '+btn('ثبت ردیف تأییدشده','create','open'))
 body.innerHTML=extra+filter+'<p id=caption></p><div id=output></div>'
 $('#period').onchange=e=>{
 const v=e.target.value,f=$('#filters').elements,d=new Date()
 if(!v)return
 d.setDate(d.getDate()-6)
 f.end.value=today();f.start.value=v==='7'?today(d):v==='m'?today().slice(0,7)+'/01':today().slice(0,4)+'/01/01'
 }
 $('#filters').onsubmit=async e=>{e.preventDefault();range=fields(e.target);try{await navigate(k)}catch(e){showError(e)}}
 if($('#user'))$('#user').onsubmit=async e=>{e.preventDefault();try{let v=await api('user',fields(e.target));e.target.reset();modal(esc(v))}catch(e){showError(e)}}
 result=await api('view',{section:k,...range})
 $('#caption').textContent=range.start+' تا '+range.end+' • ریال • مانده‌ها در پایان بازه • آزمایشی'
 paint()
}
async function ready(){
 meta=await api('meta');$('#identity').innerHTML=esc(meta.user)+' • '+(meta.role==='manager'?'مدیر':'حسابدار')+btn('خروج','logout')
 await navigate('home')
}
async function start(){
 let init=await api('init');if(init.user)return ready()
 $('#heading').textContent=init.setup?'تعریف مدیر محلی':'ورود به دفتر'
 body.innerHTML='<form class="panel login"><h2>'+esc($('#heading').textContent)+'</h2><p>'+(init.setup?'اولین مدیر را با رمز شخصی حداقل ۱۲ نویسه ایجاد کنید.':'ورود فقط روی همین رایانه')+'</p>'+input('name','نام کاربری','','','required')+input('password','گذرواژه','','','type=password required')+'<button class=primary>'+(init.setup?'ایجاد مدیر':'ورود')+'</button></form>'
 $('form').onsubmit=async e=>{e.preventDefault();try{await api(init.setup?'setup':'login',fields(e.target));await ready()}catch(e){showError(e)}}
}
document.addEventListener('click',async e=>{
 const b=e.target.closest('button[type=button]');if(!b||busy)return
 const x=b.dataset;busy=true;err.textContent=''
 try{
 if('close'in x)$('dialog').close()
 if('logout'in x){await api('logout');location.reload()}
 if(x.go){range.term='';await navigate(x.go)}
 if(x.create){await navigate('new');editor(x.create)}
 if(x.add){add(x.add,editing);update()}
 if('remove'in x){b.closest('.line').remove();update()}
 if('draft'in x){await api('draft',data());meta=await api('meta');await navigate('docs')}
 if(x.resume){let v=JSON.parse(meta.tasks.find(t=>t.id===x.resume).body);await navigate('new');editor(v.kind,v)}
 if('commit'in x){
  let v=data(),ask=['return','void'].includes(editing)
  let r=await api(ask?'ask':'post',ask?v:{request,data:v})
  $('dialog').close();meta=await api('meta');await navigate('docs')
  body.insertAdjacentHTML('afterbegin','<p class=ok>'+(ask?'درخواست ثبت شد':'ثبت موفق • سند '+r.no+' • '+esc(r.id))+'</p>')
 }
 if(x.doc){let a=await api('detail',{id:x.doc});modal('<h2>مشخصات سند</h2>'+pretty(JSON.parse(a.body))+btn('درخواست ابطال','void',x.doc))}
 if(x.void){$('dialog').close();await navigate('new');editor('void',{ref:x.void})}
 if(x.accept||x.reject){let reason=prompt('دلیل تصمیم');if(reason){await api(x.accept?'accept':'reject',{id:x.accept||x.reject,reason});meta=await api('meta');await navigate(current)}}
 if(x.page){let [i,p]=x.page.split(':');pages[i]=Number(p);paint()}
 if('backup'in x){await api('backup');await navigate(current)}
 if('restore'in x){let id=result.tables[0].rows[0]?.[1];if(id)modal(esc(await api('restore',{id})))}
 if('print'in x){let temp=pages;pages={};const t=result.tables;let o=$('#output').innerHTML;$('#output').querySelectorAll('tbody').forEach((el,i)=>el.innerHTML=t[i].rows.map(r=>'<tr>'+r.map(v=>'<td>'+esc(kinds[v]||fa(v))+'</td>').join('')+'</tr>').join(''));window.print();$('#output').innerHTML=o;pages=temp}
 if('export'in x){let a=document.createElement('a');a.href=URL.createObjectURL(await api('excel',{section:current,...range,index:x.export}));a.download=current+'.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}
 }catch(e){$('dialog').close();showError(e);window.scrollTo(0,0)}finally{busy=false}
})
start().catch(showError)
