'use strict';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)], body=$('#body'), err=$('#err');
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const btn=(s,k,v='',cl='')=>'<button type="button" class="'+cl+'" data-'+k+'="'+esc(v)+'">'+esc(s)+'</button>';
const panel=s=>'<section class="panel">'+s+'</section>', row=s=>'<div class="row">'+s+'</div>';
const fa=n=>typeof n==='number'?n.toLocaleString('fa-IR'):n??'نامشخص';
const today=(date=new Date())=>new Intl.DateTimeFormat('fa-IR-u-ca-persian-nu-latn',{year:'numeric',month:'2-digit',day:'2-digit'}).format(date);
const digits=s=>String(s).replace(/[۰-۹]/g,c=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[,٬]/g,'');
const menus={...Object.fromEntries(Object.entries(sections).map(([id,a])=>[id,a[0]])),docs:'اسناد و سوابق',fh:'پرونده FH',archive:'انتقال مانده‌ها',weekly:'گزارش هفتگی',position:'وضعیت مالی'}
const kinds={associate:'پیوند FH به پروژه',buy:'خرید',sale:'فروش',out:'خروج انبار',fh:'عملیات FH',money:'دریافت یا پرداخت',transfer:'انتقال وجه',allocate:'تخصیص اعتبار',cheque:'وضعیت چک',price:'تکمیل فاکتور خرید',delivery:'تحویل کالا',resolve:'تعیین تکلیف امانی',invest:'قرارداد سرمایه‌گذاری',investment:'گردش قرارداد',extra:'اطلاعات تکمیلی سپیدار',party:'تعریف شخص',sku:'تعریف کالا',account:'تعریف حساب',open:'افتتاحیه',return:'درخواست برگشت',void:'درخواست ابطال'};
let meta,current,range={start:'1406/01/01',end:today()<'1406/01/01'?'1406/01/01':today(),term:''},result,request,editing,busy=false,pages={};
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
const method=()=>opt('method','روش',['بانک','نقد','کارت','چک','ضمانت'])+'<div class="row cheque" hidden>'+input('bank','بانک چک')+input('number','شماره چک')+input('due','سررسید شمسی')+'</div>';
const ref=(title,items)=>sel('ref',title,items), details=(s,html)=>'<details><summary>'+s+'</summary>'+html+'</details>';
function lists(){return '<datalist id=goods>'+meta.products.map(a=>'<option value="'+esc(a.name)+'">'+esc(a.code)+'</option>').join('')+'</datalist><datalist id=people>'+meta.people.map(p=>'<option value="'+esc(p)+'"></option>').join('')+'</datalist>'}
function controls(k){return forms[k]?.()||''}
function add(group,k,v={}){
 let s='';
 if(group==='payments')s=amt()+acc()+method()+input('tracking','پیگیری')+(k==='money'?'':input('paidOn','تاریخ • پیش‌فرض سند'));else if(group==='lines'){
  s=(k==='price'?ref('ورود بدون بها',meta.lots):k==='delivery'?ref('ردیف سند',meta.lines):item()+input('unit','واحد'))+count();
  if(k!=='delivery')s+=input('price','فی ریال')+details('تخفیف',input('off','تخفیف ریال'))+'<div class=tax>'+input('tax','ارزش افزوده')+'</div>'+(k==='price'?'':tick('service','خدمت'))+(['price','buy'].includes(k)?'<div class=tax>'+tick('nonrecover','مالیات غیرقابل بازیافت')+'</div>':'')+'<strong class=subtotal></strong>'
 }else if(group==='expenses')s=k==='return'?ref('تعهد مرتبط',meta.dues)+amt():party()+opt('type','هزینه',['کمیسیون','خدمات','سایر'])+input('note','عنوان')+amt()+input('rate','یا درصد')+opt('base','مبنا',['فروش خالص','مبلغ توافقی'])+input('basis','مبنای توافقی')+input('paid','پرداخت همزمان')+acc();
 else s=sel('target','سند باز',eligible())+amt();
 const target=$('#'+group);target.insertAdjacentHTML('beforeend','<div class="line row">'+s+btn('حذف','remove')+'</div>');fill(target.lastElementChild,v);if(v.id)target.lastElementChild.dataset.lineId=v.id
}
function fill(root,v){root.querySelectorAll('[name]').forEach(el=>{if(el.name in v){if(el.type==='checkbox')el.checked=!!v[el.name];else el.value=v[el.name]}})}
function fields(root){return Object.fromEntries([...root.querySelectorAll('[name]')].filter(e=>!e.disabled&&(e.type!=='checkbox'||e.checked)).map(e=>[e.name,e.value.trim()]))}
function data(){
 let x={...fields($('#mainFields')),kind:editing}
 for(let g of ['lines','expenses','alloc'])x[g]=all('#'+g+' .line').map(el=>({...fields(el),...(el.dataset.lineId?{id:el.dataset.lineId}:{})}));
 for(let l of [x,...x.lines]){
 const p=meta.products.find(a=>a.name===l.name&&!a.id)
 if(p&&!l.service&&!l.legacy&&['buy','open','sku'].includes(x.kind))l.legacy=p.code
 }
 let other=all('#payments .line').map(fields)
 if(editing==='money')x.payments=other
 else if($('#cash')){let first=fields($('#cash'));if(first.amount)other.unshift(first);if(other.length)x.cash=other}
 return x
}
function editor(k='buy',v={}){
 request=crypto.randomUUID();editing=k;
 const manager=meta.role==='manager',types=Object.entries(kinds).filter(([t])=>manager||!['account','open'].includes(t));
 const lines=['buy','sale','price','delivery'].includes(k),paid=['buy','sale','price','fh','out','resolve'].includes(k)
 const group=(g,title)=>'<h3>'+title+'</h3><div id="'+g+'"></div>'+btn('＋ افزودن ردیف','add',g)
 $('#entry').innerHTML=lists()+'<form id=editor class=panel><div id=kind>'+'<input type=hidden name=kind value='+k+'><h3>'+esc(kinds[k])+(editingId?' • درخواست اصلاح':'')+'</h3>'+(['sale','fh'].includes(k)?sel('projectType','نوع پروژه',['KG','FK','FH'],k==='fh'?'FH':v.formal==='غیررسمی'?'FK':'KG',false):'')+'</div><div id=mainFields>'+row(input('date','تاریخ شمسی',range.end)+sel('formal','وضعیت',['رسمی','غیررسمی'])+controls(k))+row(input('note','شرح یا علت')+input('evidence','مرجع مدرک')+(['buy','price'].includes(k)?input('external','شماره فاکتور فروشنده • اختیاری'):''))+'</div>'+
 (lines?group('lines','اقلام')+'<div class=total id=total></div>':'')+
 (['sale','return'].includes(k)?details('هزینه‌های مستقیم و کمیسیون',group('expenses','تعهد اشخاص')):'')+
 (['money','allocate','cheque'].includes(k)?group('alloc','تخصیص به اسناد'):'')+
 (paid?details('جزئیات بیشتر • '+(k==='buy'||k==='price'?'پرداخت':'دریافت')+' همزمان اختیاری','<div class=row id=cash>'+amt()+acc()+method()+input('tracking','پیگیری')+input('paidOn','تاریخ • پیش‌فرض سند')+'</div>'+group('payments','روش‌های دیگر')):k==='money'?group('payments','روش‌های دیگر'):'')+
 '<div class=actions>'+btn('ذخیره پیش‌نویس','draft')+'<button class=primary>بازبینی و ثبت</button></div><p>مبلغ‌ها ریال‌اند. انبار اصلی پیش‌فرض است. تأیید نهایی نام‌های جدید را ایجاد می‌کند.</p></form>';
 if(manager&&$('#editor [name=account]'))$('#editor .actions').insertAdjacentHTML('afterbegin',btn('تعریف حساب','newaccount'))
 fill($('#mainFields'),v);if(v.cash&&$('#cash')){let a=[].concat(v.cash);fill($('#cash'),a.shift());for(let r of a)add('payments',k,r)}
 for(let r of v.payments||[])add('payments',k,r)
 if(lines&&!v.lines?.length)add('lines',k);
 for(let g of ['lines','expenses','alloc'])for(let l of v[g]||[])add(g,k,l)
 if(['sale','fh'].includes(k)){
 const type=$('[name=projectType]'),f=$('#editor').elements
 const sync=()=>{if(k==='sale'){f.formal.value=type.value==='KG'?'رسمی':'غیررسمی';f.formal.closest('label').hidden=true}update()}
 type.onchange=()=>{if((type.value==='FH')!==(k==='fh')){let next=type.value==='FH'?'fh':'sale';let v={party:f.party.value,formal:type.value==='FK'?'غیررسمی':'رسمی'};showEditor(next,v)}else sync()}
 sync()
 if(k==='sale'){
 f.code.setAttribute('list','past')
 f.code.insertAdjacentHTML('afterend','<datalist id=past></datalist>')
 const past=()=>{$('#past').innerHTML=meta.sales.filter(r=>r[2]===f.party.value).map(r=>'<option value="'+esc(r[1])+'">'+esc(r[3])+'</option>').join('')}
 f.party.addEventListener('input',past);past()
 f.code.addEventListener('change',()=>{let a=meta.sales.find(r=>r[1]===f.code.value);if(a&&a[0]!==editingId){if(a[2]!==f.party.value)return showError(Error('این کد برای مشتری دیگری است'));if(confirm('همین پروژه را برای اصلاح باز کنید؟')){dirty=false;openDocument(a[0]).catch(showError)}}})
 }
 }
 if(['money','allocate','cheque'].includes(k)){
 $('#alloc').insertAdjacentHTML('beforebegin','<div id=suggest></div>')
 suggestions()
 }
 $('#editor').addEventListener('input',()=>dirty=true)
 $('#editor').onkeydown=e=>{if(e.key==='Enter'&&e.target.tagName==='INPUT'){e.preventDefault();let a=all('#editor input,#editor select').filter(el=>el.offsetWidth&&!el.disabled);a[a.indexOf(e.target)+1]?.focus()}}
 $('#editor').oninput=update;$('#editor').onchange=update;
 $('#editor').onsubmit=async e=>{e.preventDefault();try{let x=data(),ask=['void','return'].includes(k);
 let review=ask?{}:await api('review',editingId?{replacement:editingId,after:x}:x);ask=ask||!!editingId;
 let names=[x.party,...x.expenses.map(l=>l.party)].filter(n=>n&&!meta.people.includes(n));
 let goods=x.lines.filter(l=>!l.service&&l.name&&!meta.products.some(p=>p.name===l.name)).map(l=>l.name)
 let closeNames=[]
 for(const [added,source] of [[names,meta.people],[goods,meta.products.map(p=>p.name)]]){
 for(const n of added){
 const normal=partyKey(n)
 if(normal.length<2)continue
 const nearby=source.filter(v=>partyKey(v).includes(normal)||normal.includes(partyKey(v))).slice(0,4)
 if(nearby.length)closeNames.push(n+' ← '+nearby.join('، '))
 }}
 modal((closeNames.length?'<p class=alert>پیش از تأیید نام‌های مشابه را بررسی کنید • '+esc(closeNames.join(' | '))+'</p>':'')+'<h2>'+esc(kinds[k])+' • '+esc(x.date)+'</h2>'+((names.length||goods.length)?'<p class=alert>افزودن یا تطبیق نام‌های جدید • '+esc([...names,...goods].join('، '))+'</p>':'')+'<h3>'+esc(x.party||x.name||'')+'</h3>'+esc($('#total')?.textContent||'')+(review.left!=null?'<p>مانده سند '+fa(review.left)+'</p>':'')+impactHTML(review)+pretty(x)+btn(ask?'ارسال برای مدیر':'تأیید و ثبت','commit','','primary'))
 }catch(e){showError(e)}};update()
}
function update(e){
 const f=$('#editor');if(!f)return
 if($('#suggest')&&e?.type==='input'&&['party','ref','action','date'].includes(e?.target.name))suggestions()
 if(e?.target.name==='name'&&e.target.closest('.line')){
 let a=meta.products.find(p=>p.name===e.target.value),u=e.target.closest('.line').querySelector('[name=unit]');if(a&&u)u.value=a.unit
 }
 const toggle=(el,hide)=>{el.hidden=hide;el.querySelectorAll('input,select').forEach(x=>x.disabled=hide)}
 all('.tax').forEach(el=>toggle(el,f.elements.formal.value!=='رسمی'||f.elements.mode?.value==='در انتظار فاکتور'))
 all('.cheque').forEach(el=>toggle(el,!['چک','ضمانت'].includes(el.previousElementSibling.querySelector('select').value)))
 let sum=0n,tax=0n,unknown=false
 all('#lines .line').forEach(el=>{
 let x=fields(el),out=el.querySelector('.subtotal');
 if(editing==='sale'&&out){
 let badge=el.querySelector('small')
 if(!badge){badge=document.createElement('small');el.querySelector('label').append(badge)}
 badge.textContent=x.service?'خدمت':'موجودی '+(meta.products.find(a=>a.name===x.name)?.stock??'—')
 }if(!out)return;
 try{if(!x.price||!x.qty)throw 1;let [a,b='']=digits(x.qty).split('.');if(b.length>3)throw 1;
 let net=(BigInt(a+b.padEnd(3,'0'))*BigInt(digits(x.price))+500n)/1000n-BigInt(digits(x.off||0))+BigInt(digits(x.tax||0))
 out.textContent=net.toLocaleString('fa-IR');sum+=net;tax+=BigInt(digits(x.tax||0))}catch{unknown=true;out.textContent='نامشخص'}
 })
 if($('#total'))$('#total').textContent=editing==='delivery'?'':'جمع • '+(unknown?'ناقص':sum.toLocaleString('fa-IR')+' ریال • خالص '+(sum-tax).toLocaleString('fa-IR')+' • مالیات '+tax.toLocaleString('fa-IR'))
}

const labels={kind:'عملیات',party:'شخص',qty:'مقدار',rate:'درصد',price:'فی',off:'تخفیف',amount:'مبلغ',date:'تاریخ',formal:'وضعیت',tax:'مالیات',lines:'اقلام',expenses:'هزینه‌ها',alloc:'تخصیص',note:'توضیح',id:'شناسه',name:'نام',evidence:'مدرک',cash:'تسویه',ref:'مرجع',account:'حساب',unit:'واحد',mode:'تحویل',code:'کد',actor:'کاربر',reason:'دلیل',type:'نوع',method:'روش',seq:'شماره',external:'فاکتور',project:'پروژه',category:'گروه'}
function pretty(x){return '<pre>'+esc(JSON.stringify(x,(k,v)=>k==='_digest'||v===''||Array.isArray(v)&&!v.length?undefined:v,2).replace(/"([a-zA-Z]+)":/g,(_,k)=>(labels[k]||k)+' •').replace(/[{}"]/g,''))+'</pre>'}
function modal(s){$('#content').innerHTML=s;$('dialog').showModal()}
function grid(t,i){
 let p=pages[i]||0,n=t.rows.length,chunk=30;
 let rows=t.rows.slice(p*chunk,(p+1)*chunk)
 function cell(v,j,activeRow){if(current==='cash'&&i===2&&j===1)return '<td>'+btn(v,'showcheck',activeRow.at(-1))+'</td>';if(current==='inventory'&&i===0&&j===2)return '<td>'+btn(v,'focusitem',v)+'</td>';if(current==='invest'&&i===0&&t.head[j]==='شناسه')return '<td>'+btn('گردش بانکی','contract',v)+'</td>';return '<td>'+((t.head[j]==='شناسه'&&['docs','projects','purchases'].includes(current))?btn('مشاهده','doc',v):esc(kinds[v]||fa(v)))+'</td>'}
 return panel('<div class=title><h3>'+esc(t.head[0])+' • '+fa(n)+'</h3><div class=actions>'+btn('اکسل','export',i)+(p?btn('قبلی','page',i+':'+(p-1)):'')+((p+1)*chunk<n?btn('بعدی','page',i+':'+(p+1)):'')+'</div></div><div class=scroll><table><thead><tr>'+t.head.map(v=>'<th>'+esc(v)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((v,j)=>cell(v,j,r)).join('')+'</tr>').join('')+'</tbody></table>'+(n?'':'<p>در این بازه موردی ثبت نشده است.</p>')+'</div>')
}
document.addEventListener('focusout',e=>{
 const x=e.target
 if(x.tagName==='INPUT'&&['price','off','tax','amount','paid'].includes(x.name)&&/^\d{1,18}$/.test(digits(x.value))&&!/[,٬]/.test(x.value))
 x.value=BigInt(digits(x.value)).toLocaleString('en-US')
})
function paint(){if(current==='home')return dashboard()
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
 const tools=navigation(k)
 const filter='<form class="row panel" id=filters>'+input('start','از تاریخ',range.start)+input('end','تا تاریخ',range.end)+input('term','جستجو در گزارش',range.term)+(['home','report','weekly','projects'].includes(k)?sel('version','نسخه فرمول',meta.versions.map(v=>[String(v[0]),'نسخه '+v[0]]),String(range.version??meta.versions.at(-1)[0]),false):'')+'<select id=period aria-label="بازه سریع"><option value="">بازه دلخواه</option><option value="7">هفت روز اخیر</option><option value="m">ماه جاری</option><option value="y">سال جاری</option></select><button class=primary>اعمال</button>'+btn('چاپ / PDF','print')+'</form>'
 let extra=k==='settings'?panel('<h2>پشتیبان محلی</h2><p>نسخه رمزدار به حساب فعلی ویندوز وابسته است. ارسال بیرونی غیرفعال است.</p>'+btn('پشتیبان جدید','backup')+btn('آزمون بازیابی جدا','restore')+'<form class=row id=user>'+input('name','نام حسابدار')+input('password','رمز اولیه','','','type=password minlength=12')+'<button>ایجاد حسابدار</button></form>'):''
 if((k==='home'||k==='docs')&&meta.tasks.length)extra+=panel(tasks());if(k==='settings')extra+=config()
 if(k==='archive')extra+=panel('پیش‌نمایش مستقل • '+btn('ثبت ردیف تأییدشده','create','open'))
 body.innerHTML=tools+extra+filter+'<p id=caption></p><div id=output></div>'
 $('#period').onchange=e=>{
 const v=e.target.value,f=$('#filters').elements,d=new Date()
 if(!v)return
 d.setDate(d.getDate()-6)
 f.end.value=today();f.start.value=v==='7'?today(d):v==='m'?today().slice(0,7)+'/01':today().slice(0,4)+'/01/01'
 }
 $('#filters').onsubmit=async e=>{e.preventDefault();if(dirty&&!confirm('تغییرات فرم ذخیره نشده است. ادامه؟'))return;dirty=false;range=fields(e.target);range.start=digits(range.start);range.end=digits(range.end);if(range.version)range.version=Number(range.version);else delete range.version;try{await navigate(k)}catch(e){showError(e)}}
 if($('#user'))$('#user').onsubmit=async e=>{e.preventDefault();try{let v=await api('user',fields(e.target));e.target.reset();modal(esc(v))}catch(e){showError(e)}}
 if($('#access'))$('[name=target]').onchange=e=>{$('[name=expr]').value=meta.rules[e.target.value]||''};
 if($('#access'))$('#access').onsubmit=async e=>{e.preventDefault();try{modal(esc(await api('access',fields(e.target))));e.target.reset()}catch(error){showError(error)}}
 if(k==='weekly'&&range.end===today()){let f=$('#filters').elements;let dt=new Date();dt.setDate(dt.getDate()-6);range.start=today(dt);range.end=today();f.start.value=range.start;f.end.value=range.end}
 result=await api('view',{section:k,...range})
 if(k==='cash')$('.toolbar').insertAdjacentHTML('beforeend',btn('گردش مالی','pane','flows')+btn('چک‌ها','pane','checks'))
 $('#caption').textContent=range.start+' تا '+range.end+' • ریال • مانده‌ها در پایان بازه • آزمایشی • فرمول '+result.version
 paint()
}
async function ready(){
 document.body.classList.remove('locked');meta=await api('meta');$('#identity').innerHTML=esc(meta.user)+' • '+(meta.role==='manager'?'مدیر':'حسابدار')+btn('خروج','logout')
 await navigate('home')
}
async function start(){
 let bar=$('progress');bar.value=1
 let init=await api('init');bar.value=2;await $('#splash img').decode();bar.value=3
 if(init.user)await ready()
 $('#splash').remove();if(init.user)return
 $('#heading').textContent=init.setup?'تعریف مدیر محلی':'ورود به دفتر'
 body.innerHTML='<form class="panel login"><h2>'+esc($('#heading').textContent)+'</h2><p>'+(init.setup?'اولین مدیر را با رمز شخصی حداقل ۱۲ نویسه ایجاد کنید.':'ورود فقط روی همین رایانه')+'</p>'+input('name','نام کاربری','','','required')+input('password','گذرواژه','','','type=password required')+'<button class=primary>'+(init.setup?'ایجاد مدیر':'ورود')+'</button></form><div class=brand><img src=/PAXIOM.png alt=PAXIOM><b>PAXIOM</b><small>MANAGEMENT SYSTEM</small></div>'
 $('form').onsubmit=async e=>{e.preventDefault();try{await api(init.setup?'setup':'login',fields(e.target));await ready()}catch(e){showError(e)}}
}
document.addEventListener('click',async e=>{
 const b=e.target.closest('button[type=button]');if(!b||busy)return
 const x=b.dataset;busy=true;err.textContent=''
 try{
 if('close'in x)$('dialog').close()
 if('logout'in x){await api('logout');location.reload()}
 if(x.go||x.tab){if(dirty&&!confirm('فرم ذخیره نشده است. ادامه می‌دهید؟'))return;dirty=false;range.term='';if(x.go)parentSection=x.go;await navigate(x.go||x.tab)}
 if(x.editdoc){$('dialog').close();await openDocument(x.editdoc)}
 await configure(x)
 if(x.create)showEditor(x.create);if(x.contract)showEditor('investment',{ref:x.contract})
 if(x.newaccount!==undefined){
 const f=b.closest('form')
 modal('<h3>تعریف حساب واقعی</h3><form id=inlineAccount>'+controls('account')+'<p>حساب مستقل از سند جاری ذخیره می‌شود.</p><button class=primary>تأیید ایجاد حساب</button></form>')
 const id=crypto.randomUUID()
 $('#inlineAccount').onsubmit=async e=>{e.preventDefault()
 try{const a=await api('post',{request:id,data:{...fields(e.target),kind:'account',date:f.elements.date.value}})
 meta=await api('meta');all('#editor select[name=account],#editor select[name=to]').forEach(el=>el.add(new Option(meta.accounts.find(x=>x[0]===a.id)[1],a.id)))
 $('dialog').close()}catch(ex){showError(ex);$('dialog').close()}}
 }
 if(x.focusitem){let t=result.tables;modal('<h2>'+esc(x.focusitem)+'</h2>'+[1,2].map(i=>'<h3>'+t[i].head.slice(1).map(esc).join(' • ')+'</h3>'+t[i].rows.filter(r=>r[0]===x.focusitem).map(r=>'<p>'+r.slice(1).map(v=>esc(fa(v))).join(' • ')+'</p>').join('')).join(''))}
 if(x.add){add(x.add,editing);dirty=true;update()}
 if('remove'in x){b.closest('.line').remove();dirty=true;update()}
 if('draft'in x){await api('draft',data());meta=await api('meta');dirty=false;editingId='';await navigate(parentSection)}
 if(x.resume){let v=JSON.parse(meta.tasks.find(t=>t.id===x.resume).body);showEditor(v.kind,v)}
 if('commit'in x){
  let v=data(),ask=['return','void'].includes(editing)
  if(editingId){let reason=prompt('دلیل درخواست اصلاح');if(!reason)return;ask=true;v={kind:'replace',after:v,ref:editingId,base:editingVersion,date:v.date,reason}}
  let r=await api(ask?'ask':'post',ask?v:{request,data:v})
  $('dialog').close();meta=await api('meta');dirty=false;editingId='';await navigate(parentSection)
  body.insertAdjacentHTML('afterbegin','<p class=ok>'+(ask?'درخواست ثبت شد':'ثبت موفق • سند '+r.no+' • '+esc(r.id))+'</p>')
 }
 if(x.doc){let a=await api('detail',{id:x.doc});modal('<h2>مشخصات سند</h2>'+pretty(JSON.parse(a.body))+btn('درخواست اصلاح','editdoc',x.doc)+btn('درخواست ابطال','void',x.doc))}
 if(x.void){$('dialog').close();showEditor('void',{ref:x.void})}
 if(x.accept){
 const review=await api('decisionPreview',{id:x.accept})
 modal('<h2>تأیید مدیر</h2>'+impactHTML(review)+input('decisionReason','دلیل تصمیم')+btn('تأیید نهایی','approve',x.accept,'primary'))
 $('#content').dataset.ledger=review.ledger||''
 }
 if(x.approve||x.reject){
 const reason=x.approve?$('[name=decisionReason]').value.trim():prompt('دلیل رد')
 if(!reason)throw Error('دلیل تصمیم را بنویسید')
 const data={id:x.approve||x.reject,reason}
 if(x.approve&&$('#content').dataset.ledger)data.ledger=Number($('#content').dataset.ledger)
 await api(x.approve?'accept':'reject',data);$('dialog').close();meta=await api('meta');await navigate(current)
 }
 if(x.pick){
 const t=meta.obligations.find(a=>a.id===x.pick)
 if(t&&!all('#alloc select').some(el=>el.value===t.id)){
 let amount=BigInt(digits($('#mainFields [name=amount]')?.value||0))
 const used=all('#alloc [name=amount]').reduce((s,e)=>s+BigInt(digits(e.value)||0),0n)
 add('alloc',editing,{target:t.id,amount:amount>used?String(BigInt(t.amount)<amount-used?BigInt(t.amount):amount-used):''});dirty=true
 }}
 if(x.investref){let v=fields($('#mainFields'));showEditor('investment',{ref:x.investref,date:v.date,formal:v.formal,account:v.account,amount:v.amount,action:v.action==='دریافت'?'اصل ورودی':'سود'})}
 if(x.showcheck)checkDetails(x.showcheck)
 if(x.pane!==undefined){
 all('#output>section').forEach((el,i)=>el.hidden=x.pane==='checks'?i!==2:i===2)
 }
 if(x.page){let [i,p]=x.page.split(':');pages[i]=Number(p);paint()}
 if('backup'in x){await api('backup');await navigate(current)}
 if('restore'in x){let id=result.tables[0].rows[0]?.[1];if(id)modal(esc(await api('restore',{id})))}
 if('print'in x){let temp=pages;pages={};const t=result.tables;let o=$('#output').innerHTML;$('#output').querySelectorAll('tbody').forEach((el,i)=>el.innerHTML=t[i].rows.map(r=>'<tr>'+r.map(v=>'<td>'+esc(kinds[v]||fa(v))+'</td>').join('')+'</tr>').join(''));window.print();$('#output').innerHTML=o;pages=temp}
 if('export'in x){let a=document.createElement('a');a.href=URL.createObjectURL(await api('excel',{section:current,...range,version:result.version,index:x.export}));a.download=current+'.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}
 }catch(e){$('dialog').close();showError(e);window.scrollTo(0,0)}finally{busy=false}
})
start().catch(e=>{$('#splash')?.remove();showError(e)})
