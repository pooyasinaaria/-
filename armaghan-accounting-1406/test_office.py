import unittest,tempfile,os,sqlite3,io,zipfile
from storage import *
from reports import *
from archive import xlsx,stage
from server import metadata
class Office(unittest.TestCase):
 def setUp(self):
    self.d=open_db(':memory:');migrate(self.d);migrate(self.d)
    self.d.executemany('insert into users values(?,?,?,?)',[('m','manager',b'',b''),('s','staff',b'',b'')]);self.d.commit()
    self.dt='1406/01/01'
    self.a=self.add('account',name='bank',owner='actor',opening=5000)
    self.b=self.add('account',name='cash',owner='actor')
 def tearDown(self):self.d.close()
 def add(self,t,**kw):
    x=dict(kind=t,date=self.dt,formal='رسمی')
    x.update(kw)
    return post(self.d,'m',x,uid())
 def item(self,n=10,p=100,name='A',**kw):return dict(name=name,qty=n,price=p,**kw)
 def purchase(self,n=10,p=100,**kw):return self.add('buy',party='vendor',lines=[self.item(n,p)],**kw)
 def pay(self,n,**kw):return dict(amount=n,account=self.a,**kw)
 def state(self):return Book(docs(self.d),self.dt)
 def firstline(self,i):return self.state().docs[i]['lines'][0]['id']
 def decision(self,**kw):
    r=workflow(self.d,'s','ask',dict(date=self.dt,reason='why',**kw))
    return workflow(self.d,'m','accept',dict(id=r,reason='ok'))
 def test_purchase(self):
    i=self.add('buy',party='vendor',lines=[self.item(off=10,tax=90),self.item(1,75,'print',service=True)],cash=self.pay(200))
    b=self.state();self.assertEqual((b.dues[i]['left'],b.bal[self.a],len(b.lots),metrics(b)[0][3]),(955,4800,1,75))
    self.purchase(1,130);self.assertEqual(len(self.state().items),1)
 def test_fifo(self):
    self.purchase();self.purchase(5,130)
    i=self.add('sale',party='buyer',lines=[self.item(12,150)])
    b=self.state();self.assertEqual(project(b,i)[5],1260)
    self.assertEqual(situation(b)[1][1],390)
    self.assertRaises(ValueError,self.add,'out',action='هدیه',name='A',qty=4,party='p')
    self.assertEqual(situation(self.state())[1][1],390)
 def test_partial(self):
    r=self.purchase(mode='در انتظار فاکتور');k=self.firstline(r)
    s=self.add('sale',party='buyer',lines=[self.item(6,150)])
    self.add('price',party='vendor',lines=[dict(ref=k,qty=3,price=120)])
    b=self.state();self.assertEqual(project(b,s)[5],660);self.assertEqual(project(b,s)[12],'موقت')
    self.add('price',party='vendor',lines=[dict(ref=k,qty=7,price=120)])
    b=self.state();self.assertEqual((project(b,s)[5],situation(b)[1][1],sum(v['left'] for v in b.dues.values() if v['sign']==-1)),(720,480,1200))
    self.assertRaises(ValueError,self.add,'price',party='vendor',lines=[dict(ref=k,qty=1,price=120)])
 def test_unknown(self):
    r=self.purchase(p='',mode='در انتظار فاکتور')
    self.add('out',name='A',qty=2,action='مصرف شرکت')
    self.assertIsNone(metrics(self.state())[0][6])
    self.add('price',party='vendor',lines=[dict(ref=self.firstline(r),qty=10,price=50)])
    self.assertEqual(metrics(self.state())[0][3],100)
 def test_hold(self):
    self.purchase()
    r=self.add('out',action='امانی',party='p',name='A',qty=3)
    self.add('resolve',ref=r,action='بازگشت',qty=1,party='p')
    self.add('resolve',ref=r,action='هدیه',qty=2,party='p')
    b=self.state();self.assertEqual(situation(b)[1][1],800);self.assertEqual(metrics(b)[0][3],200)
 def test_return(self):
    i=self.purchase(cash=self.pay(1000));k=self.firstline(i)
    self.decision(kind='return',ref=k,qty=2)
    self.assertEqual(self.state().dues[i]['left'],-200)
    self.assertRaises(ValueError,self.decision,kind='return',ref=k,qty=10)
 def test_project(self):
    self.purchase();x=dict(party='customer',code='KG-TEST',lines=[self.item(2,200,tax=40),self.item(1,200,'svc',service=True)],expenses=[dict(party='agent'+str(i),amount=25,type='کمیسیون') for i in range(3)],cash=self.pay(100))
    s=self.add('sale',**x);b=self.state()
    self.assertEqual(project(b,s)[8],325);self.assertEqual(b.dues[s]['left'],540);self.assertEqual(len(b.dues),5)
    self.assertRaises(ValueError,self.add,'sale',**x)
    self.decision(kind='return',ref=self.firstline(s),qty=1)
    self.assertEqual(self.state().dues[s]['left'],320)
 def test_delivery(self):
    i=self.purchase(mode='تحویل بعدی');self.assertFalse(self.state().lots)
    self.add('delivery',lines=[dict(ref=self.firstline(i),qty=5)])
    s=self.add('sale',party='buyer',mode='تحویل بعدی',lines=[self.item(5,110)])
    self.add('delivery',lines=[dict(ref=self.firstline(s),qty=2)])
    self.assertEqual(project(self.state(),s)[5],200)
 def test_fh(self):
    self.purchase()
    for t in ['کالا','نقد','کارت هدیه']:
        i=self.add('fh',code='fh1',action=t,name='A',qty=1,party='buyer',account=self.a,amount=180,evidence='doc',note='real')
    for v in [50,80]:self.add('money',action='دریافت',party='buyer',account=self.a,amount=v,alloc=[dict(target=i,amount=v)])
    b=self.state();self.assertEqual(b.dues[i]['left'],50);self.assertEqual(metrics(b)[0][0],180);self.assertEqual(situation(b)[1][1],900)
 def test_cheque(self):
    i=self.purchase(cash=self.pay(800,method='چک',number='001',due='1406/01/15'))
    b=self.state();self.assertEqual((b.bal[self.a],b.dues[i]['left']),(5000,200))
    self.add('cheque',action='برگشت',ref=i+'/cash');self.assertEqual(self.state().dues[i]['left'],1000)
    k=self.add('money',action='پرداخت',party='vendor',method='چک',amount=100,account=self.a,number='002',due='1406/01/15',alloc=[dict(target=i,amount=100)])
    self.add('cheque',action='پاس',ref=k);self.assertEqual(self.state().bal[self.a],4900)
    self.assertRaises(ValueError,self.add,'cheque',action='پاس',ref=k)
 def test_endorse(self):
    i=self.purchase()
    k=self.add('sale',party='buyer',lines=[self.item(1,150)],cash=self.pay(150,method='چک',number='123',due='1406/01/02'))
    self.add('cheque',action='واگذاری',ref=k+'/cash',party='vendor',alloc=[dict(target=i,amount=150)])
    self.assertEqual(self.state().dues[i]['left'],850)
    self.add('cheque',action='برگشت',ref=k+'/cash')
    b=self.state();self.assertEqual((b.dues[i]['left'],b.dues[k]['left'],b.bal[self.a]),(1000,150,5000))
 def test_credit(self):
    i=self.purchase(cash=self.pay(1200));j=self.purchase()
    self.add('allocate',ref=i+'/cash',alloc=[dict(target=j,amount=200)])
    self.add('transfer',account=self.a,to=self.b,amount=500)
    b=self.state();self.assertEqual(b.dues[j]['left'],800);self.assertEqual(sum(b.bal.values()),3800)
 def test_interest(self):
    k=self.add('invest',party='investor',rate=5,end='1406/04/01',amount=100000000,account=self.a)
    self.dt=jal(day(self.dt)+timedelta(days=30))
    self.add('investment',ref=k,action='بازپرداخت اصل',amount=50000000,account=self.a)
    self.dt=jal(day(self.dt)+timedelta(days=60))
    self.assertEqual(self.state().contracts[k]['profit'],10000000)
 def test_summary(self):
    for n in [100,140]:self.add('extra',action='تجمعی',name='admin',amount=n,evidence='ref')
    self.assertEqual(metrics(self.state())[0][4],140)
    self.assertRaises(ValueError,self.add,'extra',action='دوره‌ای',name='admin',amount=5,evidence='ref')
 def test_auth(self):
    i=self.purchase()
    r=workflow(self.d,'s','ask',dict(kind='void',reason='test',date=self.dt,ref=i))
    self.assertRaises(ValueError,workflow,self.d,'s','accept',dict(id=r))
    workflow(self.d,'m','reject',dict(id=r))
    self.assertIn(i,self.state().docs)
    self.assertRaises(sqlite3.IntegrityError,self.d.execute,'delete from events')
 def test_reports(self):
    self.purchase()
    for sec in ['home','report','projects','people','cash','inventory','invest','fh','docs','settings','archive']:
        result=view(self.d,'m',sec,'1406/01/01','1406/02/01')
        for t in result['tables']:
            self.assertIsNone(zipfile.ZipFile(io.BytesIO(xlsx(t['head'],t['rows']))).testzip())
    metadata(self.d,'m')
 def test_open(self):
    self.add('open',action='انبار',qty='1.25',unit='کیلو',name='item',amount=250,evidence='1')
    self.assertRaises(ValueError,self.add,'open',action='طلب',party='p',amount=5,evidence='1')
    self.assertEqual(metrics(self.state())[0][6],0)
 def test_idempotent(self):
    x=dict(kind='buy',date=self.dt,formal='رسمی',party='p',lines=[self.item()])
    self.assertEqual(post(self.d,'s',x,'same'),post(self.d,'s',x,'same'))
    self.assertEqual(len(self.state().lots),1)
    self.assertRaises(ValueError,post,self.d,'s',dict(x,party='different'),'same')
 def test_midterm(self):
    k=self.add('invest',party='investor',rate=5,end='1406/04/01',amount=120000,account=self.a)
    self.dt=jal(day(self.dt)+timedelta(days=15))
    self.add('investment',ref=k,action='بازپرداخت اصل',amount=60000,account=self.a)
    self.dt=jal(day(self.dt)+timedelta(days=15))
    self.assertEqual(self.state().contracts[k]['profit'],4500)
    ch=self.add('investment',ref=k,action='سود',amount=4500,account=self.a,method='چک',number='123',due='1406/02/10')
    self.assertEqual(view(self.d,'m','invest','1406/01/01',self.dt)['tables'][0]['rows'][0][6:9],[0,4500,0])
    self.add('cheque',ref=ch,action='پاس')
    self.assertEqual(self.state().bal[self.a],60500)
 def test_local(self):
    with tempfile.TemporaryDirectory(dir='.') as p:
        f=Path(p)/'t.sqlite';d=open_db(f);migrate(d);pwd=uid();create_user(d,'test',pwd)
        self.assertEqual(login(d,'test',pwd),'test')
        self.assertRaises(ValueError,login,d,'test','wrong')
        if os.name=='nt':
            k=backup(d,p);restore_test(Path(p)/(k+'.dpapi'),Path(p)/'restored.db')
        d.close();d=open_db(f);migrate(d);self.assertEqual(role(d,'test'),'manager');d.close()
if __name__=='__main__':unittest.main()
