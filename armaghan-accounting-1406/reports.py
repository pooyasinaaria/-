from domain import *
from storage import docs,encode,role,manager
from archive import preview
def ratio(v,b):return str((D(v)*100/b).quantize(D('.01'),rounding=ROUND_HALF_UP))+'٪' if b and v is not None else 'نامعین'
def project(b,i):
    a=b.projects[i];parts=[p for m in b.issues.values() if m['project']==i for p in m['parts']]
    cost,pending=value(parts,b.lots)
    pending|=any(l.get('sale')==i and l['delivered']<l['qty'] for l in b.lineinfo.values())
    direct=sum(v for _,j,_,v,_ in b.costs if j==i)
    commission=sum(v for _,j,t,v,_ in b.costs if j==i and t=='کمیسیون')
    profit=None if cost is None else a['net']-cost-direct
    return [a['date'],a['code'],b.people.get(a['party'],'نقدی'),a['category'],a['net'],cost,direct,commission,profit,ratio(profit,a['net']),b.dues[i]['total']-b.dues[i]['left'],b.dues[i]['left'],'موقت' if pending else 'قطعی',i]
def metrics(b):
    sales=direct=general=financial=vat=0;known=True;goods=0;temp=False
    for i in b.projects:
        row=project(b,i);sales+=row[4];temp|=row[12]=='موقت'
    for i,a in b.dues.items():
        if a['kind']=='داخلی' or (a['kind']=='FH' and b.docs[i]['kind']=='fh' and b.docs[i]['action'] in ['کالا','خدمت']):sales+=a['total']
    for m in b.issues.values():
        if m['kind'] in ['امانی','در انتظار']:continue
        c,p=value(m['parts'],b.lots);temp|=p
        if c is None:known=False;continue
        if m['kind'] in ['فروش','FH','داخلی']:goods+=c
        else:general+=c
    for dt,j,k,v,i in b.costs:
        if j:direct+=v
        else:general+=v
    manual=sum(opt(x['amount']) for x in b.extra.values())
    financial=sum(c['profit'] for c in b.contracts.values())
    return [sales,goods if known else None,direct,general,manual,financial,sales-goods-direct-general-manual-financial if known else None,sum(v for dt,t,v,i in b.taxes if t=='فروش'),sum(v for dt,t,v,i in b.taxes if t=='خرید')],temp or not known
def diff(a,z):return [None if x is None or y is None else x-y for x,y in zip(a,z)]
def situation(b):
    free=[z for l in b.lots.values() for z in l['free']]
    hold=[z for m in b.issues.values() if m['kind'] in ['امانی','در انتظار'] for z in m['parts']]
    rows=[['نقد و حساب‌ها',sum(b.bal.values())]]
    for title,parts in [('قابل فروش',free),('امانی و در انتظار',hold)]:
        v,t=value(parts,b.lots);rows.append([title+(' • موقت' if t else ''),v])
    for sign,term in [(1,'طلب'),(-1,'بدهی')]:
        for over in [False,True]:
            rows.append([term+(' • ۶۰ روز و بیشتر' if over else ' • زیر ۶۰ روز'),sum(a['left'] for a in b.dues.values() if a['sign']==sign and a['left']>0 and ((day(b.asof)-day(a['date'])).days>=60)==over)])
        rows.append([term+' • چک باز',sum(c['amount'] for c in b.cheques.values() if c['sign']==sign and c['state']=='در جریان')])
        rows.append([term+' • اعتبار و پیش‌پرداخت',sum(f['left'] for f in b.flows.values() if f['valid'] and f['sign']==-sign)+sum(-a['left'] for a in b.dues.values() if a['sign']==-sign and a['left']<0)])
    rows.extend([['مانده اصل',sum(c['principal'] for c in b.contracts.values())],['سود تعهدشده باز',sum(max(0,c['profit']-c['paid']) for c in b.contracts.values())]])
    assets=sum(r[1] for r in rows[:7] if r[1]!=None);debt=sum(r[1] for r in rows[7:])
    incomplete=any(v==None or 'موقت' in k for k,v in rows)
    for k,side in [('دارایی ثابت',1),('رهن',1),('جاری شرکا',-1),('حقوق معوق',-1),('مالیات معوق',-1),('مانده وام',-1)]:
        x=b.summaries.get(key(k));v=opt(x['amount']) if x else None
        rows.append([k,v])
        if v is None:incomplete=True
        elif side==1:assets+=v
        else:debt+=v
    tail=' • ناقص' if incomplete else ' • مدیریتی'
    return rows+[['دارایی‌های ثبت‌شده'+tail,assets],['بدهی‌های ثبت‌شده'+tail,debt],['خالص'+tail,assets-debt]]
def view(d,user,section,start,end,term=''):
    check(day(start)<=day(end),'بازه نامعتبر')
    allrows=docs(d,end);b=Book(allrows,end);q=key(term)
    def match(row):return not q or q in key(' '.join(map(str,row)))
    def table(head,rows):return dict(head=head.split('|'),rows=[r for r in rows if match(r)])
    def span(dt):return start<=dt<=end
    def who(p):return b.people.get(p,p)
    def account(i):return b.accounts.get(i,{}).get('name','—')
    tables=[];cards=[];chart=[];alerts=[]
    if section in ['home','report','projects']:
        rows=[project(b,i) for i,a in b.projects.items() if span(a['date'])]
        t=table('تاریخ|کد|مشتری|گروه|خالص|FIFO|مستقیم|کمیسیون|سود|حاشیه|تسویه|مانده|وضعیت|شناسه',rows)
        rows=t['rows']
        if section=='projects':
            tables=[t];total=sum(r[4] for r in rows);pr=None if any(r[8]==None for r in rows) else sum(r[8] for r in rows)
            cards=[['پروژه',len(rows)],['فروش',total],['سود',pr],['حاشیه وزنی',ratio(pr,total)]]+[[t['head'][j],None if any(r[j]==None for r in rows) else sum(r[j] for r in rows)] for j in [5,6,7,10,11]]
            if any(r[12]=='موقت' for r in rows):alerts.append('سود و حاشیه شامل پروژه موقت است')
        else:
            def snap(dt):
                s=jal(dt)
                return Book(docs(d,s),s)
            dt=day(start)-timedelta(days=1);prev=snap(dt);older=snap(dt-timedelta(days=(day(end)-dt).days))
            now,p=metrics(b);before,p0=metrics(prev);old,p1=metrics(older)
            a=diff(now,before);z=diff(before,old)
            cards=[['فروش خالص',a[0]],['سود خالص',a[6]],['حاشیه',ratio(a[6],a[0])],['تغییر نقد',sum(b.bal.values())-sum(prev.bal.values())]]
            if p or p0 or p1:alerts.append('بهای موقت، ناقص یا تحویل باز وجود دارد')
            if not older.docs or not prev.docs or not b.extra:alerts.append('مقایسه یا هزینه‌های تکمیلی پوشش کامل ندارند؛ اعداد فقط ثبت‌های موجودند')
            if section=='report':
                labels=['فروش خالص','بهای فروش','مستقیم','عمومی خودکار','خلاصه دستی','سود سرمایه‌گذاری','سود خالص','مالیات فروش','مالیات خرید']
                tables=[table('عملکرد|دوره|دوره قبل|سهم از فروش',[[k,a[j],z[j] if prev.docs else None,ratio(a[j],a[0])] for j,k in enumerate(labels)]),table('وضعیت مالی پایان دوره|ریال',situation(b)),table('تکمیلی|مبنا|تاریخ|ریال',[[x['name'],x['action'],x['date'],opt(x['amount'])] for x in [*b.extra.values(),*b.summaries.values()]])]
            else:
                tables=[table('تاریخ|نوع|شرح|شماره',[[a['date'],a['kind'],a.get('note',''),a['seq']] for a in reversed(allrows) if span(a['date'])][:12])]
                if role(d,user)=='manager':
                    tables.append(table('در انتظار|کاربر|شناسه',[[r['stamp'][:10],r['actor'],r['id']] for r in d.execute("select * from workflow w where action='درخواست' and not exists(select 1 from workflow v where v.ref=w.id and v.action in ('قبول','رد'))")]))
        months=(int(end[:4])-int(start[:4]))*12+int(end[5:7])-int(start[5:7])+1
        cards.append([f'میانگین فروش پروژه در {months} ماه تقویمی با احتساب ماه ناقص',rial(D(sum(r[4] for r in rows))/months) if rows else None])
        for m in sorted({r[0][:7] for r in rows}):
            rr=[r for r in rows if r[0].startswith(m)]
            s=sum(r[4] for r in rr);p=None if any(r[8]==None for r in rr) else sum(r[8] for r in rr)
            chart.append([m,len(rr),s,None if p==None else s-p,p,ratio(p,s)])
        tables.append(table('ماه پروژه|تعداد|فروش|بها و هزینه|سود|حاشیه',chart) if not q else dict(head=['ماه','تعداد','فروش','هزینه','سود','حاشیه'],rows=chart))
    elif section=='inventory':
        rows=[];layers=[];moves=[]
        for k,item in b.items.items():
            free=[];hold=[]
            for lot in b.lots.values():
                if lot['item']!=k:continue
                free.extend(lot['free']);v,t=value(lot['free'],b.lots)
                layers.append([item['name'],lot['date'],fmtq(lot['qty']),fmtq(size(lot['free'])),v,'موقت' if t else 'قطعی',lot['id']])
            for m in b.issues.values():
                if m['item']!=k:continue
                if m['kind'] in ['امانی','در انتظار']:hold.extend(m['parts'])
                for j,x,y in m['parts']:moves.append([item['name'],m['date'],m['kind'],fmtq(y-x),piece(b.lots[j],x,y)[0],j,m['id']])
            v,t=value(free+hold,b.lots)
            rows.append([item['code'],item.get('legacy',''),item['name'],item['unit'],fmtq(size(free)),fmtq(size(hold)),v,'موقت' if t else 'قطعی'])
        tables=[table('کد|کد قبلی|کالا|واحد|قابل فروش|امانی|ارزش کل|بها',rows),table('کالا|ورود|مقدار|باقی|ارزش آزاد|وضعیت|شناسه ورود',layers),table('کالا|تاریخ|خروج|مقدار|بها|ورود|شناسه خروج',moves),table('تعدیل فاکتور|مبدأ|مقصد|مقدار|قبلی|فعلی|تفاوت',[[r['invoice'],r['lot'],r['target'],fmtq(r['q']),r['before'],r['after'],r['delta']] for r in b.adjust])]
    elif section in ['people','fh']:
        rows=[]
        for k,a in b.dues.items():
            if section=='fh' and a['kind']!='FH':continue
            src=b.docs.get(a['ref'],{})
            rows.append([who(a['party']),a['date'],a['kind'],src.get('code',''),src.get('formal',''),'طلب' if a['sign']==1 else 'بدهی',a['total'],a['total']-a['left'],a['left'],(day(end)-day(a['date'])).days,k])
        tables=[table('شخص|تاریخ|نوع|کد|وضعیت|جهت|تعهد|تسویه|مانده|روز|شناسه',rows)]
        cards=[[k,sum(r[8] for r in tables[0]['rows'] if r[5]==k)] for k in ['طلب','بدهی']]
        if section=='people':
            tables.append(table('طرف|تاریخ|قلم|تعداد|فی|سند',[[who(a.get('party','')),a['date'],l.get('name',''),l.get('qty'),l.get('price'),a['id']] for a in allrows for l in a.get('lines',[]) if span(a['date'])]))
    if section in ['cash','people']:
        if section=='cash':tables.append(table('حساب|مالک|بانک|نوع|مانده|شناسه',[[a['name'],a['owner'],a.get('bank',''),a.get('category',''),b.bal[k],k] for k,a in b.accounts.items()]))
        tables.extend([table('طرف|تاریخ|حساب|روش|دریافت مثبت|تخصیص‌نیافته|اعتبار|شناسه',[[who(f['party']),f['date'],account(f['account']),f['method'],f['sign']*f['total'],f['left'],'فعال' if f['valid'] else 'برگشتی یا ضمانت',i] for i,f in b.flows.items() if span(f['date'])]),table('طرف|شماره|سررسید|نوع|مبلغ|وضعیت|شناسه',[[who(c['party']),c['no'],c['due'],'دریافتنی' if c['sign']==1 else 'پرداختنی',c['amount'],c['state'],i] for i,c in b.cheques.items()]),table('وجه|تعهد|مبلغ',b.links)])
    if section in ['invest','people']:
        def pending(i):
            return sum(f['total'] for k,f in b.flows.items() if f.get('contract')==i and f['action']=='سود' and b.cheques.get(k,{}).get('state')=='در جریان')
        tables.append(table('طرف|شروع|پایان|نرخ|اصل باز|سود|سود پرداخت قطعی|چک سود در جریان|سود بدون تسویه یا چک|شناسه',[[who(c['party']),c['start'],c['end'],str(c['rate']),c['principal'],c['profit'],c['paid']-pending(i),pending(i),c['profit']-c['paid'],i] for i,c in b.contracts.items()]))
    if section=='docs':
        tables=[table('شماره|تاریخ|نوع|شخص|کد|کاربر|شناسه|شرح',[[a['seq'],a['date'],a['kind'],a.get('party',''),a.get('code',''),a['actor'],a['id'],a.get('note','')] for a in reversed(allrows) if span(a['date'])])]
    if section=='archive':
        manager(d,user);rows,_,_=preview(d)
        alerts.append('نامزدهای افتتاحیه • واحد و مانده و مدرک را پیش از ثبت مستقل بررسی کنید')
        linked={key(x['source']):x for x in b.docs.values() if x['kind']=='open' and x.get('source')}
        current=d.execute('select hash from archive order by rowid desc limit 1').fetchone()
        for r in rows:
            ref=f'{current[0][:12]}/{r[0]}/{r[1]}/{r[2]}'
            x=linked.pop(key(ref),None)
            delta=None
            if x and r[2] in ['فروشنده','مشتری'] and x.get('scale') in ('ریال','تومان'):
                try:delta=amt(x['amount'])-amt(r[4])*(10 if x['scale']=='تومان' else 1)
                except ValueError:pass
            r.extend([ref,x['seq'] if x else 'بررسی نشده',delta])
        if linked:alerts.append('برخی افتتاحیه‌ها به ردیفی در آخرین آرشیو متصل نیستند')
        tables=[table('کاربرگ|ردیف|نوع|عنوان|مقدار خام|فی|کنترل|مرجع ردیف|سند|اختلاف ریال طرف حساب',rows)]
    if section=='settings':
        manager(d,user)
        tables=[table('زمان|نسخه|وضعیت',[[a['stamp'],a['id'],'محلی • مقصد تنظیم نشده'] for a in d.execute('select * from snapshots order by stamp desc')]),table('زمان|عامل|اقدام|مرجع|شناسه',[[a['stamp'],a['actor'],a['action'],a['ref'],a['id']] for a in d.execute('select * from workflow order by seq desc')])]
    return dict(cards=cards,tables=tables,chart=chart,alerts=alerts)
