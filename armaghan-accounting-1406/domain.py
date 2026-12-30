"""Deterministic local event replay. Inventory cost follows slices of the original lot."""
from decimal import Decimal as D, ROUND_HALF_UP, InvalidOperation, getcontext
from collections import defaultdict
from datetime import date, timedelta
from uuid import uuid4
import re
getcontext().prec=60
def uid():return uuid4().hex
def check(ok,msg):
    if not ok:raise ValueError(msg)
def clean(x):
    return ' '.join(str(x or '').translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩يك','01234567890123456789یک')).split())
def key(x):return re.sub(r'[\s‌ـ]+','',clean(x)).casefold()
def number(x,places=0,positive=False):
    v=clean(str(x)).replace('٬',',')
    check(re.fullmatch(r'(?:\d{1,18}|\d{1,3}(?:,\d{3}){1,5})(?:\.\d+)?',v),'عدد نامعتبر یا خالی')
    v=D(v.replace(',',''))
    check(v.as_tuple().exponent>=-places and (v>0 or not positive),'دقت یا مقدار عدد مجاز نیست')
    return v
def rial(x):return int(D(x).to_integral_value(rounding=ROUND_HALF_UP))
def amt(x):return int(number(x,0,True))
def opt(x):return int(number(x or '0'))
def qty(x):return int(number(x,3,True)*1000)
def fmtq(x):return format(D(x)/1000,'f')
def leap(y):return (y-1403)%33 in (0,5,9,13,17,21,25,29)
def first(y):return date(2024,3,20)+timedelta(days=sum(365+leap(i) for i in range(1403,y))-sum(365+leap(i) for i in range(y,1403)))
def day(s):
    s=clean(s)
    check(re.fullmatch(r'14\d\d/\d\d/\d\d',s),'تاریخ شمسی به شکل 1406/01/01 لازم است')
    y,m,d=map(int,s.split('/'))
    check(1<=m<=12 and 1<=d<=(31 if m<7 else 30 if m<12 or leap(y) else 29),'روز یا ماه نامعتبر')
    return first(y)+timedelta(days=(m-1)*30+min(m-1,6)+d-1)
def jal(d):
    y=d.year-621
    if d<first(y):y-=1
    n=(d-first(y)).days
    m,k=divmod(n,31) if n<186 else divmod(n-186,30)
    return f'{y:04}/{m+(1 if n<186 else 7):02}/{k+1:02}'
def portion(total,start,q,size):
    return rial(D(total)*(start+q)/size)-rial(D(total)*start/size)
def line(l,formal,pending=False):
    q=qty(l['qty']);tax=opt(l.get('tax'));off=opt(l.get('off'))
    check(formal or not tax,'برای مالیات، وضعیت رسمی را مشخص کنید')
    if pending and not l.get('price'):
        check(not tax and not off,'برای تخفیف و مالیات، مبلغ لازم است')
        return q,None,0
    net=rial(D(q)*number(l['price'],0,True)/1000)-off
    check(net>0,'مبلغ خالص باید مثبت باشد')
    return q,net,tax
def piece(lot,lo,hi):
    """Sum rounded interval differences. Unknown cost propagates."""
    value=0;temp=False
    for a,b,c,p in lot['bands']:
        x=max(lo,a);y=min(hi,b)
        if y<=x:continue
        if c is None:return None,True
        value+=portion(c,x-a,y-x,b-a);temp|=p
    return value,temp
def value(parts,lots):
    total=0;pending=False
    for k,x,y in parts:
        c,p=piece(lots[k],x,y)
        if c is None:return None,True
        total+=c;pending|=p
    return total,pending
def take(parts,n):
    result=[]
    while n:
        check(parts,'مقدار قابل استفاده کافی نیست')
        k,x,y=parts.pop(0);m=min(n,y-x)
        result.append((k,x,x+m));n-=m
        if x+m<y:parts.insert(0,(k,x+m,y))
    return result
def size(parts):return sum(y-x for _,x,y in parts)

class Book:
    def __init__(self,docs,asof):
        self.asof=asof;self.docs={};self.people={};self.items={};self.accounts={};self.bal=defaultdict(int)
        self.lots={};self.issues={};self.projects={};self.dues={};self.flows={};self.links=[]
        self.cheques={};self.contracts={};self.costs=[];self.extra={};self.adjust=[];self.summaries={}
        self.taxes=[];self.seen=set();self.cases={};self.associations=[];self.lineinfo={};self.codes=set()
        for e in docs:
            if e['kind'] in ['party','sku','account'] and e['date']<=asof:self.apply(e)
        self.repriced={l['id']:e['revisionSeq'] for e in docs if 'revisionSeq' in e for l in [e]+e.get('expenses',[])}
        timeline=[]
        for e in docs:
            if e['kind'] in ['party','sku','account'] or e['date']>asof:continue
            timeline.append((e['date'],e['seq'],0,e))
            if e['kind'] not in ('buy','sale','price','fh','out','resolve'):continue
            payments=e.get('cash') or []
            for j,r in enumerate(payments if isinstance(payments,list) else [payments]):
                dt=clean(r.get('paidOn','')) or e['date']
                day(dt)
                check(dt>=e['date'],'برای پیش‌پرداخت قدیمی، وجه ثبت‌شده را تخصیص دهید')
                if dt>e['date'] and dt<=asof:timeline.append((dt,e['seq'],j+1,(e,r,j)))
        for dt,seq,part,entry in sorted(timeline):
            if not part:self.apply(entry);continue
            e,r,j=entry
            self.dt=dt;self.seq=e['seq'];self.i=e['id']
            i=e['id'];source=i+'/'+str(j) if isinstance(e['cash'],list) else i
            sign=-1 if e['kind'] in ('buy','price') else 1
            p=key(e.get('party')) or self.dues[i]['party']
            self.cash(r,p,sign,i if i in self.dues else None,source)
        for c in self.contracts.values():self.accrue(c,asof)
    def once(self,*v):
        check(v not in self.seen,'شناسه یا سند تکراری است')
        self.seen.add(v)
    def person(self,name):
        name=clean(name);k=key(name);check(k,'طرف حساب لازم است')
        self.people.setdefault(k,name);return k
    def item(self,l):
        k=key(l.get('name'));u=clean(l.get('unit')) or 'عدد'
        check(k,'نام کالا لازم است')
        if k not in self.items:
            code=clean(l.get('code')) or 'G'+l['id'][:7].upper()
            self.once('sku',key(code))
            self.items[k]=dict(id=l['id'],name=clean(l['name']),code=code,unit=u)
        a=self.items[k]
        if l.get('legacy'):
            old=clean(l['legacy'])
            if not a.get('legacy'):self.once('legacy',key(old));a['legacy']=old
            check(key(a['legacy'])==key(old),'کد قبلی کالا با نگاشت موجود متفاوت است')
        check(not l.get('unit') or u==a['unit'],'واحد شمارش با تعریف کالا متفاوت است')
        if a['unit'] in ['عدد','دست','بسته']:check(qty(l['qty'])%1000==0,'این واحد تعداد صحیح لازم دارد')
        return k
    def due(self,i,p,sign,v,kind,ref,dt):
        check(i not in self.dues and p,'طرف حساب یا شناسه تعهد نامعتبر')
        self.dues[i]=dict(id=i,party=p,sign=sign,total=v,left=v,kind=kind,ref=ref,date=dt)
    def allocate(self,f,targets):
        for a in targets:
            t=self.dues.get(a['target']);v=amt(a['amount'])
            check(t and t['party']==f['party'] and t['sign']==f['sign'],'جهت یا طرف تخصیص نادرست است')
            if self.repriced.get(t['id'],0)>self.seq and v>t['left']:
                v=max(0,t['left'])
                if not v:continue
            check(v<=min(t['left'],f['left']),'تخصیص بیشتر از مانده است')
            f['left']-=v;t['left']-=v;self.links.append([f['id'],t['id'],v])
    def flow(self,i,x,p,sign,ref,targets=None):
        v=amt(x['amount']);acc=x.get('account','');method=x.get('method','بانک')
        check(acc in self.accounts,'حساب واقعی را تعریف و انتخاب کنید')
        check(self.accounts[acc]['date']<=self.dt,'تاریخ پیش از افتتاح حساب است')
        f=dict(id=i,party=p,sign=sign,total=v,left=v,account=acc,method=method,date=self.dt,ref=ref,valid=True)
        self.flows[i]=f
        check(method!='افتتاحیه','روش نامعتبر')
        if method in ['چک','ضمانت']:
            no=key(x.get('number'));due=x.get('due','')
            check(no and day(due)>=day(self.dt),'شماره یا سررسید چک معتبر نیست')
            self.once('cheque',acc,no)
            self.cheques[i]=dict(id=i,no=no,due=due,issued=self.dt,bank=x.get('bank') or self.accounts[acc].get('bank',''),tracking=x.get('tracking',''),formal=self.docs.get(self.i,{}).get('formal',''),state='ضمانت' if method=='ضمانت' else 'در جریان',party=p,sign=sign,amount=v,account=acc)
            if method=='ضمانت':
                check(not targets,'چک ضمانتی تسویه نیست');f['valid']=False;return
        else:
            check(method in ['بانک','نقد','کارت','انتقال','افتتاحیه'],'روش نامعتبر')
            if method!='افتتاحیه':self.bal[acc]+=sign*v
        self.allocate(f,targets or [])
    def cash(self,x,p,sign,target,ref):
        if isinstance(x,list):
            for j,r in enumerate(x):
                check(r.get('amount') and r.get('method')!='ضمانت','مبلغ و روش پرداخت را کامل کنید')
                self.cash(r,p,sign,target,ref+'/'+str(j))
            return
        if not x or not x.get('amount') or (x.get('paidOn') and clean(x['paidOn'])!=self.dt):return
        v=amt(x['amount']);n=min(v,self.dues[target]['left']) if target else 0
        self.flow(ref+'/cash',x,p,sign,ref,[dict(target=target,amount=n)] if n else [])
    def undo_flow(self,i):
        f=self.flows[i];f['valid']=False
        for src,t,v in self.links:
            if src==i:self.dues[t]['left']+=v
    def cheque(self,x):
        i=x['ref'];c=self.cheques.get(i);action=x['action']
        check(c and c['state'] in ['در جریان','واگذار شده','ضمانت'],'وضعیت چک بسته است')
        if action=='واگذاری':
            check(c['state']=='در جریان' and c['sign']==1,'فقط چک دریافتی قابل واگذاری است')
            p=self.person(x['party']);f=dict(id=self.i,party=p,total=c['amount'],left=c['amount'],sign=-1,valid=True,method='واگذاری',account=c['account'],ref=i,date=self.dt)
            self.flows[self.i]=f;self.allocate(f,x.get('alloc',[]));c.update(state='واگذار شده',assigned=self.i,assignedTo=p,assignedOn=self.dt);return
        if action=='پاس':
            check(c['state']!='ضمانت','چک ضمانت قابل پاس مستقیم نیست')
            if c['state']=='در جریان':self.bal[c['account']]+=c['amount']*c['sign']
        else:
            check(action in ['برگشت','ابطال'],'وضعیت نامعتبر')
            self.undo_flow(i)
            if c.get('assigned'):self.undo_flow(c['assigned'])
        c.update(state=action,changed=self.dt)
    def receive(self,l,k,q,c,pending,source):
        i=l['id'];check(i not in self.lots,'ورود تکراری')
        self.lots[i]=dict(id=i,item=k,qty=q,origin=source,date=self.dt,bands=[(0,q,c,pending)],free=[(i,0,q)],priced=0 if pending else q)
    def issue(self,l,k,q,kind,project='',party=''):
        parts=[]
        for lot in self.lots.values():
            if lot['item']!=k:continue
            n=min(q,size(lot['free']));parts+=take(lot['free'],n);q-=n
            if not q:break
        check(q==0,'موجودی قابل فروش کافی نیست')
        self.issues[l['id']]=dict(id=l['id'],item=k,parts=parts,kind=kind,project=project,party=party,date=self.dt,doc=self.i)
        return parts
    def price(self,l,p,formal):
        lot=self.lots.get(l['ref']);check(lot and self.lineinfo[lot['origin']]['party']==p,'ورود مرجع یا فروشنده نادرست است')
        q,net,tax=line(l,formal);a=lot['priced'];b=a+q
        check(b<=lot['qty'],'بیش از مقدار بدون فاکتور')
        old=lot['bands'].pop();check(old[3] and old[0]==a,'بخش قبلاً قیمت‌گذاری شده است')
        cost=net+(tax if l.get('nonrecover') else 0)
        lot['bands'].append((a,b,cost,False))
        if b<old[1]:lot['bands'].append((b,old[1],None if old[2] is None else old[2]-portion(old[2],0,q,old[1]-a),True))
        lot['priced']=b
        for target,parts in [('انبار',lot['free'])]+[(m['id'],m['parts']) for m in self.issues.values()]:
            for origin,x,y in parts:
                lo=max(a,x);hi=min(b,y)
                if origin!=lot['id'] or hi<=lo:continue
                prev=None if old[2] is None else portion(old[2],lo-a,hi-lo,old[1]-a)
                now=piece(lot,lo,hi)[0]
                self.adjust.append(dict(invoice=self.i,lot=origin,target=target,q=hi-lo,before=prev,after=now,delta=None if prev is None else now-prev))
        return net,tax
    def purchase(self,x,p,formal):
        mode=x.get('mode','تحویل شده');pending=mode=='در انتظار فاکتور'
        if x.get('external'):self.once('bill',p,key(x['external']))
        check(x.get('lines'),'اقلام را وارد کنید')
        gross=0
        for l in x['lines']:
            if self.t=='price':
                net,tax=self.price(l,p,formal)
            else:
                q,net,tax=line(l,formal,pending)
                check(not pending or not tax,'مالیات هنگام تکمیل سند ثبت می‌شود')
                cost=net if not l.get('nonrecover') else net+tax
                info=dict(id=l['id'],party=p,qty=q,net=net,tax=tax,doc=self.i,delivered=0,returned=0,cost=cost,pending=pending)
                self.lineinfo[l['id']]=info
                if l.get('service'):
                    check(not pending and l.get('name'),'خدمت نیازمند نام و مبلغ قطعی است')
                    proj=l.get('project','');check(not proj or proj in self.projects,'پروژه یافت نشد')
                    self.costs.append((self.dt,proj,'خدمات',cost,self.i))
                else:
                    k=self.item(l);info['item']=k
                    if mode!='تحویل بعدی':
                        self.receive(l,k,q,cost,pending,l['id']);info['delivered']=q
            if not pending:
                gross+=net+tax
                self.taxes.append((self.dt,'خرید',tax,self.i))
        if not pending:self.due(self.i,p,-1,gross,'خرید',self.i,self.dt)
        self.cash(x.get('cash'),p,-1,None if pending else self.i,self.i)
    def delivery(self,l):
        info=self.lineinfo.get(l['ref']);n=qty(l['qty'])
        check(info and 'item' in info and info['delivered']+n<=info['qty'],'مقدار تحویل بیش از مانده است')
        if 'sale' in info:
            self.issue(l,info['item'],n,'فروش',info['sale'])
            self.issues[l['id']]['line']=info['id']
        else:
            self.receive(l,info['item'],n,portion(info['cost'],info['delivered'],n,info['qty']),False,info['id'])
        info['delivered']+=n
    def sale(self,x,p,formal):
        code=clean(x.get('code')) or ('KG' if formal else 'FK')+'-'+self.dt[:4]+'-'+str(self.seq).zfill(3)
        self.once('project',key(code));check(x.get('lines'),'قلم فروش لازم است')
        project=self.projects[self.i]=dict(code=code,party=p,net=0,tax=0,date=self.dt,category=x.get('category') or code.split('-')[0],title=x.get('note',''))
        for l in x['lines']:
            q,net,tax=line(l,formal);project['net']+=net;project['tax']+=tax
            info=dict(id=l['id'],party=p,qty=q,delivered=q,returned=0,net=net,tax=tax,sale=self.i,doc=self.i)
            self.lineinfo[l['id']]=info
            if not l.get('service'):
                k=self.item(l);info['item']=k
                if x.get('mode')=='تحویل بعدی':info['delivered']=0
                else:self.issue(l,k,q,'فروش',self.i)
        for l in x.get('expenses',[]):
            a=self.person(l['party'])
            base=project['net'] if l.get('base')=='فروش خالص' else opt(l.get('basis'))
            v=rial(number(l['rate'],4,True)*base/100) if l.get('rate') else amt(l['amount'])
            check(v>0,'مبنای درصد لازم است')
            self.costs.append((self.dt,self.i,l['type'],v,l['id']))
            self.due(l['id'],a,-1,v,l['type'],self.i,self.dt)
            if l.get('paid'):self.cash(dict(amount=l['paid'],account=l['account']),a,-1,l['id'],l['id'])
        gross=project['net']+project['tax']
        self.taxes.append((self.dt,'فروش',project['tax'],self.i))
        if not p:
            payments=x.get('cash',[]);payments=payments if isinstance(payments,list) else [payments]
            check(sum(amt(r['amount']) for r in payments)==gross and all(r['method'] in ['نقد','بانک','کارت'] and (not r.get('paidOn') or clean(r['paidOn'])==self.dt) for r in payments),'فروش بدون نام باید کامل تسویه شود')
            p='@'+self.i
        self.due(self.i,p,1,gross,'فروش',self.i,self.dt)
        self.cash(x.get('cash'),p,1,self.i,self.i)

    def reverse_line(self,x):
        n=qty(x['qty']);l=self.lineinfo.get(x['ref'])
        check(l and l.get('item') and l['returned']+n<=l['delivered'],'مقدار برگشت یا مرجع نامعتبر')
        net,tax=[portion(l[k],l['returned'],n,l['qty']) if l[k]!=None else None for k in ['net','tax']]
        if 'sale' in l:
            j=l['sale'];proj=self.projects[j];left=n
            for m in self.issues.values():
                if m['project']!=j or m['item']!=l['item'] or m.get('line',m['id'])!=l['id']:continue
                k=min(size(m['parts']),left)
                for part in take(m['parts'],k):
                    lot=self.lots[part[0]];lot['free'].append(part);lot['free'].sort()
                left-=k
            check(left==0,'خروج مرجع کافی نیست')
            proj['net']-=net;proj['tax']-=tax
            self.taxes.append((self.dt,'فروش',-tax,self.i))
            for a in x.get('expenses',[]):
                target=self.dues[a['ref']];v=amt(a['amount'])
                check(target['ref']==j and target['sign']==-1 and v<=target['total'],'اصلاح هزینه نامعتبر')
                target['total']-=v;target['left']-=v
                self.costs.append((self.dt,j,target['kind'],-v,self.i))
        else:
            j=l['doc'];lot=self.lots.get(x.get('lot') or l['id'])
            check(lot and lot['origin']==l['id'] and not l['pending'],'لایه قطعی مرجع لازم است')
            take(lot['free'],n)
            self.taxes.append((self.dt,'خرید',-tax,self.i))
        l['returned']+=n
        self.dues[j]['left']-=net+tax;self.dues[j]['total']-=net+tax
    def accrue(self,c,until):
        end=min(c['end'],until);days=max(0,(day(end)-day(c['last'])).days)
        c['raw']+=D(c['principal'])*c['rate']*days/3000
        c['last']=end;c['profit']=rial(c['raw'])
    def investment(self,x,p):
        check(x.get('method')!='ضمانت','ضمانت، دریافت یا پرداخت سرمایه نیست')
        v=amt(x['amount']);i=self.i if self.t=='invest' else x.get('ref')
        check(i,'قرارداد لازم است')
        if self.t=='invest':
            check(day(x['end'])>day(self.dt),'تاریخ پایان لازم است')
            self.contracts[i]=dict(id=i,party=p,principal=0,rate=number(x['rate'],5,True),end=x['end'],last=self.dt,raw=D(0),paid=0,profit=0,start=self.dt,plan=x.get('plan',''))
        if x.get('defer') and self.t=='invest':
            self.contracts[i]['agreed']=v
            return
        c=self.contracts[i];self.accrue(c,self.dt)
        action=x.get('action','اصل ورودی') if self.t!='invest' else 'اصل ورودی'
        sign=1 if action=='اصل ورودی' else -1
        check(action in ('اصل ورودی','سود','بازپرداخت اصل'),'نوع رویداد سرمایه معتبر نیست')
        if action=='سود':c['paid']+=v
        else:
            c['principal']+=sign*v;check(c['principal']>=0,'بازپرداخت بیشتر از اصل')
        self.flow(self.i,x,c['party'],sign,i);self.flows[self.i]['left']=0
        self.flows[self.i]['contract']=i;self.flows[self.i]['action']=action
    def apply(self,x):
        self.dt=x['date'];self.i=x['id'];self.t=x['kind'];self.seq=x['seq']
        i,t,dt=self.i,self.t,self.dt
        day(dt);self.docs[i]=x;formal=x.get('formal')=='رسمی'
        p=self.person(x['party']) if x.get('party') else ''
        if t in ['buy','sale','price','fh','out','money','invest','extra','open','transfer','investment']:
            check(x.get('formal') in ['رسمی','غیررسمی'],'وضعیت رسمی الزامی است')
        if t in ['buy','price','money','fh','invest','party']:check(p,'طرف حساب لازم است')
        if t=='party':self.once('person',p)
        elif t=='sku':
            check(key(x['name']) not in self.items,'کالا موجود است')
            self.item(dict(x,qty='1'))
        elif t=='account':
            k=key(x['name']);check(k and x.get('owner'),'نام و مالک حساب لازم است')
            self.once('account',k);self.accounts[i]=x;self.bal[i]=opt(x.get('opening'))
        elif t in ['buy','price']:self.purchase(x,p,formal)
        elif t=='sale':self.sale(x,p,formal)
        elif t=='delivery':
            for l in x['lines']:self.delivery(l)
        elif t=='return':self.reverse_line(x)
        elif t in ['out','resolve']:
            typ=x['action'];n=qty(x['qty'])
            if typ not in ['مصرف شرکت']:check(p,'گیرنده لازم است')
            if t=='out':
                k=self.item(x);parts=self.issue(x,k,n,typ,'',p)
            else:
                source=self.issues[x['ref']]
                check(source['kind'] in ['امانی','در انتظار'],'مبدأ امانی نیست')
                parts=take(source['parts'],n);k=source['item']
                if typ=='بازگشت':
                    for a in parts:self.lots[a[0]]['free'].append(a);self.lots[a[0]]['free'].sort()
                    return
                self.issues[i]=dict(id=i,item=k,parts=parts,kind=typ,project='',party=p,date=dt,doc=i)
            check(typ in ['امانی','در انتظار','مصرف شرکت','هدیه','نمونه','داخلی'],'نوع خروج معتبر نیست')
            if typ=='داخلی':
                v=opt(x.get('amount')) or value(parts,self.lots)[0]
                check(v,'قیمت واقعی لازم است')
                self.due(i,p,1,v,'داخلی',i,dt);self.cash(x.get('cash'),p,1,i,i)
        elif t=='fh':
            case=key(x['code']);check(case and x.get('evidence') and x.get('note'),'کد پرونده، علت و مستند لازم‌اند')
            check(self.cases.setdefault(case,p)==p,'پرونده متعلق به شخص دیگری است')
            a=x['action'];v=amt(x['amount'])
            if a=='کالا':self.issue(x,self.item(x),qty(x['qty']),'FH',i,p)
            elif a in ['نقد','کارت هدیه','امانت وجه']:
                self.flow(i+'/fund',dict(account=x['account'],amount=v),p,-1,i);self.flows[i+'/fund']['left']=0
            else:check(a=='خدمت','ماهیت پرونده نامعتبر')
            self.due(i,p,1,v,'FH',i,dt);self.cash(x.get('cash'),p,1,i,i)
        elif t=='associate':
            fh=x['ref'];project=x['project'];v=amt(x['amount'])
            check(fh in self.dues and self.dues[fh]['kind']=='FH' and project in self.projects,'پرونده یا پروژه نامعتبر است')
            check(self.dues[fh]['party']==self.projects[project]['party'],'طرف حساب یکسان نیست')
            offset=sum(z[2] for z in self.associations if z[0]==fh)
            check(offset+v<=self.dues[fh]['total'],'مبلغ بیش از مانده قابل اتصال است')
            self.associations.append((fh,project,v,offset))
        elif t=='money':
            check(x['action'] in ['دریافت','پرداخت'] and x.get('method')!='افتتاحیه','نوع وجه معتبر نیست')
            payments=x.get('payments',[])
            targets=[dict(z,amount=amt(z['amount'])) for z in x.get('alloc',[])]
            for j,r in enumerate([x]+payments):
                left=amt(r['amount']);pieces=[]
                while targets and left:
                    n=min(left,targets[0]['amount']);left-=n;targets[0]['amount']-=n
                    pieces.append(dict(target=targets[0]['target'],amount=n))
                    if not targets[0]['amount']:targets.pop(0)
                self.flow(i if not j else i+'/'+str(j),r,p,1 if x['action']=='دریافت' else -1,x.get('ref',''),pieces)
            check(not targets,'تخصیص بیشتر از کل وجه است')
        elif t=='allocate':
            f=self.flows[x['ref']];check(f['valid'],'وجه نامعتبر')
            self.allocate(f,x['alloc'])
        elif t=='transfer':
            v=amt(x['amount']);a=x['account'];b=x['to']
            check(a!=b and all(k in self.accounts and self.accounts[k]['date']<=dt for k in [a,b]),'دو حساب متفاوت لازم است')
            self.bal[a]-=v;self.bal[b]+=v
            for sign,account in [(-1,a),(1,b)]:
                link=i+str(sign)
                self.flows[link]=dict(id=link,party='',sign=sign,total=v,left=0,account=account,method='انتقال',date=dt,ref=i,valid=True)
        elif t=='cheque':
            self.cheque(x)
            if x['action'] in ['برگشت','ابطال']:
                f=self.flows[x['ref']]
                if f.get('contract'):
                    c=self.contracts[f['contract']];self.accrue(c,dt)
                    if f['action']=='سود':c['paid']-=f['total']
                    else:c['principal']-=f['sign']*f['total']
        elif t in ['invest','investment']:self.investment(x,p)
        elif t=='extra':
            k=key(x['name']);check(k and x.get('evidence'),'سرفصل و مستند لازم است')
            check(k not in {key(v) for v in ['چاپ','هدیه','سود سرمایه‌گذار','بسته‌بندی','کمیسیون','خدمات','مصرف شرکت']},'این هزینه خودکار است')
            if x['action']=='وضعیت مالی':self.summaries[k]=x
            else:
                scope=(k,dt[:4]);mode=x['action']
                check(not any(a[:2]==scope and a[2]!=mode for a in self.extra),'اختلاط دوره‌ای و تجمعی برای این سرفصل مجاز نیست')
                self.extra[scope+(mode,dt if mode=='دوره‌ای' else '')]=x
            opt(x.get('amount') or '');check(str(x.get('amount','')).strip(),'مبلغ لازم است')
        elif t=='open':
            check(x.get('evidence'),'مرجع افتتاحیه لازم است')
            self.once('opening',key(x['evidence']))
            if x.get('source'):self.once('source',key(x['source']))
            a=x['action']
            if a=='انبار':
                k=self.item(x);n=qty(x['qty']);self.receive(x,k,n,amt(x['amount']),False,i)
            elif a in ['طلب','بدهی','FH']:self.due(i,p,-1 if a=='بدهی' else 1,amt(x['amount']),a,i,dt)
            elif a in ['چک پرداختنی','چک دریافتنی']:
                check(p,'طرف حساب چک لازم است')
                self.flow(i,dict(x,method='چک'),p,-1 if a=='چک پرداختنی' else 1,i);self.flows[i]['left']=0
            elif a=='سرمایه':
                check(p and day(x['end'])>day(dt),'قرارداد ناقص')
                self.contracts[i]=dict(id=i,party=p,principal=amt(x['amount']),rate=number(x['rate'],5,True),end=x['end'],last=dt,raw=D(0),paid=0,profit=0,start=dt,plan=x.get('plan',''))
                if x.get('interest'):self.due(i,p,-1,amt(x['interest']),'سود قبلی',i,dt)
            else:raise ValueError('نوع افتتاحیه نامعتبر')
        else:raise ValueError('نوع عملیات نامعتبر')
