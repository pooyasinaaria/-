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
    outgoing,incoming,payable,receivable,_=exposure(b)
    rows.extend([['تعدیل خالص اعتبار دریافتی',incoming+receivable-sum(r[1] for r in rows[3:7])],['تعدیل خالص اعتبار پرداختی',outgoing+payable-debt]])
    assets+=rows[-2][1];debt+=rows[-1][1]
    incomplete=any(v==None or 'موقت' in k for k,v in rows)
    for k,side in [('دارایی ثابت',1),('رهن',1),('جاری شرکا',-1),('حقوق معوق',-1),('مالیات معوق',-1),('مانده وام',-1)]:
        x=b.summaries.get(key(k));v=opt(x['amount']) if x else None
        rows.append([k,v])
        if v is None:incomplete=True
        elif side==1:assets+=v
        else:debt+=v
    tail=' • ناقص' if incomplete else ' • مدیریتی'
    return rows+[['دارایی‌های ثبت‌شده'+tail,assets],['بدهی‌های ثبت‌شده'+tail,debt],['خالص'+tail,assets-debt]]
import formula
def exposure(b,party=None):
    # Separate customer and supplier balances, preserving unallocated credits.
    totals=[0,0,0,0,0]
    for p in ([party] if party is not None else b.people):
        for j,sign in enumerate([-1,1]):
            net=sum(a['left'] for a in b.dues.values() if a['party']==p and a['sign']==sign)
            net-=sum(f['left'] for f in b.flows.values() if f['valid'] and f['party']==p and f['sign']==sign)
            totals[j]+=max(net,0);totals[1-j]+=max(-net,0)
            totals[j+2]+=sum(c['amount'] for c in b.cheques.values() if c['party']==p and c['sign']==sign and c['state']=='در جریان')
        for c in b.contracts.values():
            if c['party']==p:
                totals[0]+=c['principal']+max(0,c['profit']-c['paid'])
                totals[1]+=max(0,c['paid']-c['profit'])
                totals[4]+=rial(D(c['principal'])*c['rate']*max(0,(day(c['end'])-day(b.asof)).days)/3000)
    return totals
def view(d,user,section,start,end,term='',version=None):
    start=clean(start);end=clean(end)
    check(day(start)<=day(end),'بازه نامعتبر')
    allrows=docs(d,end);b=Book(allrows,end);q=key(term)
    def match(row):return not q or q in key(' '.join(map(str,row)))
    def table(head,rows):return dict(head=head.split('|'),rows=[r for r in rows if match(r)])
    def span(dt):return start<=dt<=end
    def who(p):return b.people.get(p,p)
    def account(i):return b.accounts.get(i,{}).get('name','—')
    tables=[];cards=[];chart=[];alerts=[]
    history=formula.versions(d)
    active=history[-1] if version is None else next((v for v in history if v[0]==version),None)
    check(active,'نسخه فرمول پیدا نشد')
    rules=formula.rules(d,active[0])
    def margin(profit,sales,kind='margin'):
        return formula.percentage(rules[kind],profit,sales)
    def calculated(a):
        try:a[6]=formula.evaluate(rules['net'],dict(zip(formula.NAMES,a)))
        except ValueError:a[6]=None;alerts.append('نتیجه فرمول ناقص یا نامعین است')
        return a
    debt,claim,pay,recv,future=exposure(b)
    balances=[['کل بدهی',debt+pay],['کل مطالبات',claim+recv]]
    if section=='purchases':
        tables=[table('شماره|تاریخ|فروشنده|وضعیت|تعهد|مانده|شناسه',[[x['seq'],x['date'],x['party'],x['formal'],b.dues.get(x['id'],{}).get('total'),b.dues.get(x['id'],{}).get('left'),x['id']] for x in reversed(allrows) if x['kind'] in ['buy','price'] and span(x['date'])])]
        cards=[['تعداد خرید',len(tables[0]['rows'])]]
    if section in ['home','report','projects']:
        rows=[project(b,i) for i,a in b.projects.items() if span(a['date'])]
        for r in rows:
            try:r[8]=formula.evaluate(rules['project'],formula.project_values(r))
            except ValueError:r[8]=None;alerts.append('سود پروژه نامعین است')
            r[9]=margin(r[8],r[4],'projectMargin')
        t=table('تاریخ|کد|مشتری|گروه|خالص|FIFO|مستقیم|کمیسیون|سود|حاشیه|تسویه|مانده|وضعیت|شناسه',rows)
        rows=t['rows']
        if section=='projects':
            tables=[t];total=sum(r[4] for r in rows);pr=None if any(r[8]==None for r in rows) else sum(r[8] for r in rows)
            cards=[['پروژه',len(rows)],['فروش',total],['سود',pr],['حاشیه وزنی',margin(pr,total,'projectMargin')]]+[[t['head'][j],None if any(r[j]==None for r in rows) else sum(r[j] for r in rows)] for j in [5,6,7,10,11]]
            if any(r[12]=='موقت' for r in rows):alerts.append('سود و حاشیه شامل پروژه موقت است')
        else:
            def snap(dt):
                s=jal(dt)
                return Book(docs(d,s),s)
            dt=day(start)-timedelta(days=1);prev=snap(dt);older=snap(dt-timedelta(days=(day(end)-dt).days))
            now,p=metrics(b);before,p0=metrics(prev);old,p1=metrics(older)
            a=calculated(diff(now,before));z=calculated(diff(before,old))
            cards=[['فروش خالص',a[0]],['سود خالص',a[6]],['حاشیه',margin(a[6],a[0])],['تغییر نقد',sum(b.bal.values())-sum(prev.bal.values())]]
            if section=='report':
                for name,expr in rules.items():
                    if name.startswith(('custom:','percent:')):
                        try:v=formula.evaluate(expr,dict(zip(formula.NAMES,a)),name.startswith('percent:'))
                        except ValueError:v=None;alerts.append('شاخص تکمیلی ناقص است')
                        cards.append([name.split(':',1)[1],v])
                try:share=formula.evaluate(rules['expense'],{'هزینه':sum(a[1:6]) if None not in a[1:6] else None,'فروش':a[0]},True)
                except ValueError:share='نامعین'
                cards.append(['درصد هزینه',share])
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
            chart.append([m,len(rr),s,None if p==None else s-p,p,margin(p,s,'projectMargin')])
        tables.append(table('ماه پروژه|تعداد|فروش|بها و هزینه|سود|حاشیه',chart) if not q else dict(head=['ماه','تعداد','فروش','هزینه','سود','حاشیه'],rows=chart))
        if section in ('home','report'):
            chart=[];first=day(start)
            while first<=day(end):
                last=first
                while last<day(end) and jal(last+timedelta(days=1))[:7]==jal(first)[:7]:last+=timedelta(days=1)
                part=calculated(diff(metrics(snap(last))[0],metrics(snap(first-timedelta(days=1)))[0]))
                chart.append([jal(first)[:7],sum(jal(first)<=r[0]<=jal(last) for r in rows),part[0],None if part[6] is None else part[0]-part[6],part[6],margin(part[6],part[0])])
                first=last+timedelta(days=1)
            if section=='report':
                tables.append(dict(head=['شاخص','نتیجه','نسخه'],rows=[[k,v,active[0]] for k,v in cards]))
                tables[-2]=dict(head=['ماه','پروژه','فروش','هزینه','سود','حاشیه'],rows=chart)
            else:
                inv=situation(b)[1:3]
                cards=[['کل فروش',a[0]],['سود خالص',a[6]],*balances,['موجودی بانک و نقد',sum(b.bal.values())],['ارزش انبار',None if any(r[1] is None for r in inv) else sum(r[1] for r in inv)]]
                tables=[table('آخرین پروژه‌ها|مشتری|تاریخ|فروش|سود',[[r[1],r[2],r[0],r[4],r[8]] for r in sorted(rows,key=lambda r:r[0],reverse=True)[:6]]),table('چک نزدیک سررسید|طرف|سررسید|مبلغ',sorted([[c['no'],who(c['party']),c['due'],c['amount']] for c in b.cheques.values() if c['state']=='در جریان' and (day(c['due'])-day(end)).days<=14],key=lambda r:r[2])[:8])]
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
            profiles=[]
            for p in b.people:
                roles=set()
                contact=''
                for doc in allrows:
                    if key(doc.get('party'))==p:
                        kind=doc['kind']
                        if kind=='party':
                            roles.add(doc.get('category',''));contact=doc.get('contact','')
                        if kind in ('buy','sale','invest','fh'):roles.add({'buy':'تأمین‌کننده','sale':'مشتری','invest':'سرمایه‌گذار','fh':'FH'}[kind])
                    for l in doc.get('expenses',[]):
                        if key(l.get('party'))==p:roles.add(l.get('type','هزینه مستقیم'))
                profiles.append([who(p),'، '.join(sorted(roles)),contact])
            tables.append(table('شخص|نقش‌ها|تماس',profiles))
            tables.append(table('طرف|تاریخ|قلم|تعداد|فی|سند',[[who(a.get('party','')),a['date'],l.get('name',''),l.get('qty'),l.get('price'),a['id']] for a in allrows for l in a.get('lines',[]) if span(a['date'])]))
    if section in ['cash','people']:
        if section=='cash':tables.append(table('حساب|مالک|بانک|نوع|مانده|شناسه',[[a['name'],a['owner'],a.get('bank',''),a.get('category',''),b.bal[k],k] for k,a in b.accounts.items()]))
        tables.extend([table('طرف|تاریخ|حساب|روش|دریافت مثبت|تخصیص‌نیافته|اعتبار|شناسه',[[who(f['party']),f['date'],account(f['account']),f['method'],f['sign']*f['total'],f['left'],'فعال' if f['valid'] else 'برگشتی یا ضمانت',i] for i,f in b.flows.items() if span(f['date'])]),table('طرف|شماره|سررسید|نوع|مبلغ|وضعیت|بانک|حساب|مالک|نوع حساب|رسمیت|صدور|واگذار به|تاریخ واگذاری|تغییر وضعیت|پیگیری|شناسه',[[who(c['party']),c['no'],c['due'],'دریافتنی' if c['sign']==1 else 'پرداختنی',c['amount'],c['state'],c.get('bank') or 'نامشخص',account(c['account']),b.accounts[c['account']]['owner'],b.accounts[c['account']].get('category',''),c['formal'],c['issued'],who(c.get('assignedTo','')),c.get('assignedOn',''),c.get('changed',''),c['tracking'],i] for i,c in sorted(b.cheques.items(),key=lambda z:z[1]['due'])]),table('وجه|تعهد|مبلغ',b.links)])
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
    if section in ('fh','projects','people'):
        related=[]
        for fh,i,v,offset in b.associations:
            a=b.dues[fh];paid=max(0,min(v,a['total']-a['left']-offset))
            related.append([who(a['party']),b.projects[i]['code'],b.docs[fh].get('code',''),v,paid,v-paid])
        if related:tables.append(table('طرف|پروژه|پرونده|ارتباط اطلاعاتی|وصول مرتبط|مانده مرتبط',related))
    if section=='cash':
        official=sum(b.bal[i] for i,c in b.accounts.items() if c.get('category')=='رسمی شرکت')
        cards=[['حساب‌های رسمی',official],['سایر حساب‌ها',sum(b.bal.values())-official],*balances,['بدهی باز',debt],['چک پرداختنی',pay],['طلب باز',claim],['چک دریافتنی',recv],['سود آینده بر اصل فعلی',future]]
    if section=='people':
        rows=[ [who(p),*exposure(b,p)] for p in b.people if not q or q in key(who(p))]
        tables.insert(0,dict(head=['شخص','بدهی باز','طلب باز','چک پرداختنی','چک دریافتنی','سود آتی'],rows=rows))
        cards=[['بدهی',sum(r[1]+r[3] for r in rows)],['طلب',sum(r[2]+r[4] for r in rows)]]
    if section=='inventory':
        goods=tables[0]['rows']
        cards=[['تعداد کالا',len(goods)],['ارزش موجودی',None if any(r[-2] is None for r in goods) else sum(r[-2] for r in goods)],['دارای موجودی',sum(D(r[4])>0 for r in goods)]]
    return dict(cards=cards,tables=tables,chart=chart,alerts=list(dict.fromkeys(alerts)),version=active[0],margin=margin(a[6],a[0]) if section=='home' else '')
