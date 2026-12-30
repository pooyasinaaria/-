const forms=Object.create(null)
// Section contract: title, icon, allowed actions, nested reports.
const sections={
 home:['خانه','⌂',[],[]],
 purchases:['خرید','▤',['buy','price','delivery','return'],['docs']],
 projects:['فروش و پروژه‌ها','◇',['sale','delivery','return','associate'],['fh','docs']],
 inventory:['انبار','⬡',['out','resolve','sku'],[]],
 cash:['بانک','▥',['money','transfer','cheque','allocate','investment','account'],['people']],
 people:['اشخاص','♙',['party'],[]],
 invest:['سرمایه‌گذاری','◈',['invest','investment'],[]],
 report:['گزارش‌ها','▥',['extra'],['projects','weekly','position','docs']],
 settings:['تنظیمات','⚙',[],['archive','docs']]
}
let parentSection='home',editingId='',editingVersion=null,dirty=false
function navigation(k){
 if(sections[k]&&!sections[parentSection][3].includes(k))parentSection=k
 if(!sections[parentSection][3].includes(k)&&sections[k])parentSection=k
 const manager=meta.role==='manager',section=sections[parentSection]
 $('nav').innerHTML=Object.entries(sections).filter(([id])=>manager||id!=='settings').map(([id,[title,icon]])=>btn(icon+'　'+title,'go',id,id===parentSection?'active':'')).join('')
 $('footer').textContent='● محلی　 '+(navigator.onLine?'شبکه در دسترس':'آفلاین')+'　 پشتیبان '+(meta.last?.slice(0,10)||'ثبت نشده')
 const actions=section[2].filter(t=>manager||t!=='account')
 let tabs=section[3].length?[parentSection,...section[3]]:[]
 return '<div class=toolbar>'+actions.map((a,j)=>btn('＋ '+kinds[a],'create',a,j?'':'primary')).join('')+tabs.map(t=>btn(parentSection==='cash'&&t==='people'?'بدهی و مطالبات':menus[t],'tab',t,t===k?'active':'')).join('')+'</div><div id=entry></div>'
}
function impactHTML(r){
 const values=(labels,amounts)=>amounts?.length?'<div class="effects">'+amounts.map((v,i)=>'<div>'+labels[i]+'<strong>'+esc(fa(v))+'</strong></div>').join('')+'</div>':''
 return (r.changed||[]).map(([code,cost,next,profit,revised])=>'<p>'+esc(code)+' • بها '+fa(cost)+' ← '+fa(next)+' • سود '+fa(profit)+' ← '+fa(revised)+'</p>').join('')+values(['فروش خالص','بهای کالا','مستقیم','از جمله کمیسیون','سود','حاشیه'],r.profit)+(r.impact?'<h3>تغییر در مانده‌ها • ریال</h3>':'')+values(['نقد','انبار آزاد','بدهی','طلب','مالیات فروش','مالیات خرید','سود'],r.impact)
}
function chartHTML(){
 const rows=result.chart,top=Math.max(1,...rows.flatMap(r=>[Math.abs(r[2]),Math.abs(r[4]||0)]))
 return panel('<h3>فروش و سود ماهانه　 <small>🔵 فروش　 🟢 سود خالص　 • ریال</small></h3><div class=months>'+rows.map(r=>'<div>'+[2,4].map(j=>'<i class="'+(r[j]<0?'loss':j===4?'gain':'')+'" style="height:'+Math.abs(r[j]||0)*110/top+'px"><span>'+esc(fa(r[j]))+'</span></i>').join('')+'<b>'+esc(r[0])+'</b></div>').join('')+'</div>')
}
function dashboard(){
 $('#output').innerHTML='<div class=cards>'+result.cards.map(([s,v],j)=>'<button type=button class=card data-go="'+['report','report','cash','people','cash','inventory'][j]+'">'+esc(s)+'<strong>'+esc(fa(v))+'</strong>'+(j===1?esc(result.margin):'')+'</button>').join('')+'</div>'+chartHTML()+'<div class=duo>'+result.tables.map(grid).join('')+'</div>'+result.alerts.map(s=>'<p class=alert>'+esc(s)+'</p>').join('')
}
function config(){
 return panel('<h3>فرمول‌های مدیریت • ریال و درصد</h3><p>حاشیه • سود / فروش × ۱۰۰　 |　 درصد هزینه • هزینه / فروش × ۱۰۰　 |　 متغیرهای شرکت • فروش، کالا، مستقیم، عمومی، دستی، مالی　 |　 + − × ÷ و درصد</p>'+row(sel('target','شاخص',[['net','سود خالص'],['project','سود پروژه'],['margin','حاشیه کل'],['projectMargin','حاشیه پروژه'],['expense','درصد هزینه'],['custom','شاخص ریالی جدید'],['percent','شاخص درصدی جدید'],...Object.keys(meta.rules).filter(s=>s.includes(':')).map(s=>[s,s.split(':')[1]])],'net',false)+input('customTitle','عنوان شاخص جدید')+sel('sample','پروژه نمونه',meta.projects))+'<p>پروژه • فروش، کالا، مستقیم (شامل کمیسیون)، کمیسیون، وصول، مانده</p>'+input('expr','فرمول فعلی',meta.rules.net)+btn('پیش‌نمایش','preview')+btn('بازگشت به پایه','resetformula')+details('تاریخچه',meta.versions.map(v=>'<p>'+esc(v.join(' • '))+'</p>').join('')))+panel('<h3>مدیریت کاربران</h3><form class=row id=access>'+input('name','کاربر')+sel('op','عملیات',['غیرفعال','فعال','رمز',['manager','مدیر'],['staff','حسابدار']])+input('password','رمز تازه','','','type=password')+'<button>اعمال تغییر</button></form>')
}
let previewRequest
async function configure(x){
 if('preview'in x||'resetformula'in x){
 let target=$('[name=target]').value
 if(['custom','percent'].includes(target))target=target+':'+$('[name=customTitle]').value.trim()
 let expr='preview'in x?$('[name=expr]').value:({project:'فروش - کالا - مستقیم',margin:'سود / فروش * 100',projectMargin:'سود / فروش * 100',expense:'هزینه / فروش * 100'})[target]|| (target.startsWith('percent:')?'عمومی / فروش * 100':meta.versions[0][1])
 previewRequest={expr,target,project:$('[name=sample]').value,version:meta.versions.at(-1)[0],...range}
 previewRequest.version=meta.versions.at(-1)[0]
 let pair=await api('formula',previewRequest)
 previewRequest.pair=pair
 modal('<h3>تغییر سود خالص</h3>'+esc(range.start+' تا '+range.end)+'<p>قبلی '+fa(pair[0])+' • جدید '+fa(pair[1])+'</p>'+esc(expr)+btn('فعال‌سازی','activate'))
 }
 if('activate'in x){
 await api('formula',{...previewRequest,activate:true})
 $('dialog').close();meta=await api('meta');delete range.version;await navigate('settings')
 }
}
function showEditor(k,v={},id=''){
 if(dirty&&!confirm('فرم ذخیره نشده است. ادامه می‌دهید؟'))return
 dirty=false;editingId=id;editingVersion=v.revision||null;editor(k,v);$('#entry').scrollIntoView({block:'start'})
}
async function openDocument(id){
 const v=JSON.parse((await api('detail',{id})).body)
 if(!['buy','sale'].includes(v.kind))return modal(pretty(v))
 showEditor(v.kind,v,id)
}
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}})
