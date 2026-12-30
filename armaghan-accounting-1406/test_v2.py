"""Independent synthetic acceptance checks for the shared event engine."""
import test_office as old
from storage import *
from reports import *
from server import api
from archive import xlsx
import tempfile, io, zipfile, unittest
from xml.etree import ElementTree as ET
class Acceptance(unittest.TestCase):
    setUp=old.Office.setUp
    tearDown=old.Office.tearDown
    item=old.Office.item
    add=old.Office.add
    state=old.Office.state
    purchase=old.Office.purchase
    pay=old.Office.pay
    firstline=old.Office.firstline
    decision=old.Office.decision
    def test_invalid(self):
        for bad in [dict(formal=''),dict(date='1406/13/01')]:
            self.assertRaises(ValueError,self.purchase,**bad)
        self.assertRaises(ValueError,self.add,'buy',party='vendor',lines=[self.item(),self.item(-1)])
        self.assertEqual(len(self.state().docs),2)
        self.assertFalse(self.state().lots)
    def test_split(self):
        k=self.firstline(self.purchase(mode='در انتظار فاکتور'))
        s=self.add('sale',party='buyer',lines=[self.item(6,150)])
        for q,p in [(4,120),(3,110),(3,140)]:self.add('price',party='vendor',lines=[dict(ref=k,qty=q,price=p)])
        b=self.state()
        self.assertEqual((project(b,s)[5],situation(b)[1][1]),(700,530))
    def test_fh_total(self):
        self.purchase()
        for t in ['کالا','نقد','کارت هدیه']:
            self.add('fh',code='fh1',action=t,name='A',qty=1,party='buyer',account=self.a,amount=180,evidence='doc',note='test',cash=self.pay(50))
        self.assertEqual(view(self.d,'m','fh',self.dt,self.dt,'fh1')['cards'][0][1],390)
        self.assertEqual(self.state().bal[self.a],4790)
    def test_pending(self):
        self.purchase()
        r=self.add('out',action='در انتظار',party='p',name='A',qty=3)
        self.add('resolve',ref=r,action='مصرف شرکت',qty=3,party='p')
        self.assertEqual(situation(self.state())[1][1],700)
        self.assertRaises(ValueError,self.add,'resolve',ref=r,action='هدیه',qty=1,party='p')
    def test_received(self):
        i=self.purchase()
        k=self.add('sale',party='buyer',lines=[self.item(2,150)],cash=self.pay(300,method='چک',number='123',due='1406/01/02'))
        self.add('cheque',action='واگذاری',ref=k+'/cash',party='vendor',alloc=[dict(target=i,amount=300)])
        self.add('cheque',action='پاس',ref=k+'/cash')
        b=self.state()
        self.assertEqual((b.dues[i]['left'],b.dues[k]['left'],b.bal[self.a]),(700,0,5000))
    def test_profit_end(self):
        k=self.add('invest',party='investor',rate=5,end='1406/01/31',amount=60000,account=self.a)
        self.dt='1406/01/31'
        self.add('investment',ref=k,action='سود',amount=3000,account=self.a)
        self.add('investment',ref=k,action='بازپرداخت اصل',amount=60000,account=self.a)
        self.dt='1406/02/15'
        c=self.state().contracts[k]
        self.assertEqual((c['profit'],c['paid'],c['principal']),(3000,3000,0))
    def test_opening_details(self):
        for t in ['طلب','بدهی','FH','چک پرداختنی','چک دریافتنی','سرمایه']:
            self.add('open',action=t,party='p',amount=100,evidence=t,account=self.a,number=t,due='1406/01/15',end='1406/02/15',rate=5)
        b=self.state()
        self.assertEqual((len(b.cheques),len(b.contracts),metrics(b)[0][6]),(2,1,0))
    def test_manager_once(self):
        i=self.purchase()
        r=workflow(self.d,'s','ask',dict(kind='void',reason='test',date=self.dt,ref=i))
        workflow(self.d,'m','accept',dict(id=r))
        self.assertRaises(ValueError,workflow,self.d,'m','accept',dict(id=r))
        self.assertNotIn(i,self.state().docs)
        self.assertRaises(sqlite3.IntegrityError,self.d.execute,"update workflow set action='x'")
    def test_weighted(self):
        self.purchase()
        for n,p in [(2,200),(1,100)]:self.add('sale',party='buyer',lines=[self.item(n,p)])
        v=view(self.d,'m','projects',self.dt,self.dt,'buyer')
        self.assertEqual(v['cards'][3][1],'40.00٪')
        self.assertEqual(len(view(self.d,'m','projects','1406/02/01','1406/02/20')['tables'][0]['rows']),0)
        t=v['tables'][0]
        root=ET.fromstring(zipfile.ZipFile(io.BytesIO(xlsx(t['head'],t['rows']))).read('xl/worksheets/sheet1.xml'))
        self.assertEqual([[''.join(c.itertext()) for c in r] for r in root.findall('.//{*}row')],[[str(z if z is not None else 'نامشخص') for z in r] for r in [t['head']]+t['rows']])
    def test_bill(self):
        self.purchase(external='T1',cash=self.pay(1000,method='نقد'))
        self.assertRaises(ValueError,self.purchase,external='T1')
        b=self.state()
        self.assertEqual((len(b.lots),len(b.items),len(b.people),b.bal[self.a]),(1,1,1,4000))
    def test_combined(self):
        self.add('buy',party='vendor',lines=[self.item(1,75,'print',service=True)])
        self.add('invest',party='investor',rate=5,end='1406/04/01',amount=12000,account=self.a)
        self.dt='1406/01/31'
        for n in [100,140]:self.add('extra',action='تجمعی',name='admin',amount=n,evidence='ref')
        self.assertEqual(metrics(self.state())[0][6],-815)
    def test_reload(self):
        with tempfile.TemporaryDirectory(dir='.') as folder:
            f=Path(folder)/'test.db'
            x=dict(kind='buy',date=self.dt,party='vendor',formal='رسمی',lines=[self.item()])
            i=post(self.d,'s',x,'round-trip')
            with closing(open_db(f)) as c:self.d.backup(c)
            with closing(open_db(f)) as c:
                migrate(c)
                self.assertEqual(post(c,'s',x,'round-trip'),i)
                self.assertEqual(len(Book(docs(c),self.dt).lots),1)
    def test_service_zero(self):
        self.purchase()
        self.add('out',action='مصرف شرکت',name='A',qty=10)
        self.add('buy',party='vendor',lines=[self.item(service=True)])
        self.purchase()
        b=self.state()
        self.assertEqual((len(b.lots),len(b.items),metrics(b)[0][3]),(2,1,2000))
    def test_mixed(self):
        i=self.purchase(cash=[self.pay(200),self.pay(300,method='چک',number='01',due=self.dt)])
        self.assertEqual(exposure(self.state())[:3],[500,0,300])
        self.add('cheque',ref=i+'/1/cash',action='پاس')
        self.assertEqual(self.state().bal[self.a],4500)
    def test_unallocated(self):
        i=self.purchase()
        f=self.add('money',action='پرداخت',account=self.a,amount=300,party='vendor')
        self.assertEqual(self.state().dues[i]['left'],1000)
        self.assertEqual(exposure(self.state())[:2],[700,0])
        self.add('allocate',ref=f,alloc=[dict(target=i,amount=300)])
        self.assertEqual(exposure(self.state())[:2],[700,0])
    def test_replace(self):
        i=self.purchase()
        self.decision(kind='replace',ref=i,after=dict(kind='buy',party='b',formal='رسمی',date=self.dt,lines=[self.item(2,120)]))
        self.assertEqual(situation(self.state())[1][1],240)
        self.assertNotIn(i,self.state().docs)
    def test_mixed_alloc(self):
        a=self.purchase();b=self.purchase()
        self.add('money',party='vendor',action='پرداخت',amount=300,account=self.a,payments=[self.pay(850)],alloc=[dict(target=a,amount=1000),dict(target=b,amount=150)])
        self.assertEqual(exposure(self.state())[0],850)
    def test_access(self):
        api(self.d,'m','access',dict(name='s',op='غیرفعال'))
        self.assertRaises(ValueError,role,self.d,'s')
        api(self.d,'m','access',dict(name='s',op='فعال'))
        self.assertEqual(role(self.d,'s'),'staff')
    def test_formula(self):
        self.purchase();self.add('sale',party='buyer',lines=[self.item(2,200)])
        x=dict(start=self.dt,end=self.dt,expr='فروش × ۸۰٪',version=0)
        self.assertRaises(ValueError,api,self.d,'s','formula',x)
        pair=api(self.d,'m','formula',x);self.assertEqual(pair,[200,320])
        api(self.d,'m','formula',dict(x,activate=True,pair=pair))
        for v,profit in [(0,200),(None,320)]:
            r=view(self.d,'m','home',self.dt,self.dt,version=v)
            self.assertEqual((r['cards'][1][1],r['chart'][0][4]),(profit,profit))
        self.assertEqual(metrics(self.state())[0][6],200)
    def test_unsafe(self):
        for s in ['x()','فروش/0','فروش+1','(سود)','فروش ** 2','فروش + کالا']:
            self.assertRaises(ValueError,formula.evaluate,s,{'فروش':10,'کالا':None})
    def test_contract(self):
        i=self.add('invest',amount=5000,party='p',rate=5,end='1406/03/01',defer=True)
        self.assertEqual(exposure(self.state())[0],0)
        self.add('investment',ref=i,action='اصل ورودی',amount=5000,account=self.a)
        self.assertEqual(exposure(self.state())[0],5000)
    def test_associate(self):
        self.purchase()
        i=self.add('sale',party='p',lines=[self.item(1,200)])
        f=self.add('fh',code='f',action='نقد',party='p',account=self.a,amount=80,note='test',evidence='test')
        self.add('associate',ref=f,project=i,amount=60)
        self.assertRaises(ValueError,self.add,'associate',ref=f,project=i,amount=25)
        self.add('money',party='p',account=self.a,action='دریافت',amount=60,alloc=[dict(target=f,amount=60)])
        self.assertEqual((exposure(self.state())[1],metrics(self.state())[0][0]),(220,200))
    def test_block_consumed(self):
        i=self.purchase()
        self.add('sale',party='client',lines=[self.item(3,120)])
        self.assertRaises(ValueError,self.decision,kind='replace',ref=i,after=dict(kind='buy',party='other',formal='رسمی',date=self.dt,lines=[self.item(2,120,service=True)]))
        self.assertIn(i,self.state().docs)
        self.assertEqual(situation(self.state())[1][1],700)
    def test_project_versions(self):
        self.purchase()
        i=self.add('sale',party='buyer',lines=[self.item(2,200)])
        x=dict(start=self.dt,end=self.dt,expr='فروش × ۲۵٪',version=0,target='project',project=i)
        pair=api(self.d,'m','formula',x)
        self.assertEqual(pair,[200,100])
        api(self.d,'m','formula',dict(x,activate=True,pair=pair))
        self.assertEqual(view(self.d,'m','projects',self.dt,self.dt)['cards'][2][1],100)
        self.assertEqual(view(self.d,'m','projects',self.dt,self.dt,version=0)['cards'][2][1],200)
        self.assertRaises(ValueError,api,self.d,'m','formula',x)
    def test_new_indicator(self):
        self.purchase()
        self.add('sale',party='buyer',lines=[self.item(2,200)])
        x=dict(start=self.dt,end=self.dt,expr='فروش × ۱۰٪',version=0,target='custom:آزمون')
        pair=api(self.d,'m','formula',x)
        api(self.d,'m','formula',dict(x,activate=True,pair=pair))
        self.assertIn(['آزمون',40],view(self.d,'m','report',self.dt,self.dt)['cards'])
    def test_customer_advance(self):
        self.purchase()
        i=self.add('sale',party='buyer',lines=[self.item(2,200)])
        self.add('money',party='buyer',action='دریافت',account=self.a,amount=500)
        self.assertEqual(exposure(self.state(),'buyer')[:2],[100,0])
        self.assertEqual(self.state().dues[i]['left'],400)
    def test_roles(self):
        self.purchase()
        self.add('sale',party='customer',lines=[self.item(2,200)],expenses=[dict(party='vendor',amount=50,type='کمیسیون')])
        self.add('invest',party='vendor',rate=5,end='1406/04/01',amount=500,account=self.a)
        b=self.state()
        self.assertEqual(len(b.people),2)
        self.assertEqual(exposure(b,'vendor')[0],1550)
    def test_receivable(self):
        self.purchase()
        i=self.add('sale',party='buyer',lines=[self.item(1,100)],cash=self.pay(30,method='چک',number='c',due=self.dt))
        self.assertEqual(exposure(self.state(),'buyer')[:4],[0,70,0,30])
        self.add('cheque',ref=i+'/cash',action='پاس')
        self.assertEqual(exposure(self.state(),'buyer')[:4],[0,70,0,0])
        self.assertEqual(self.state().bal[self.a],5030)
    def test_legacy_upgrade(self):
        i=self.purchase()
        d=self.d
        d.executescript('DROP TABLE disabled; DELETE FROM migration WHERE version=2; PRAGMA user_version=1;')
        migrate(d);migrate(d)
        self.assertIn(i,self.state().docs)
        self.assertEqual(d.execute('pragma integrity_check').fetchone()[0],'ok')
        self.assertEqual(d.execute('pragma user_version').fetchone()[0],2)
    def test_invalid_mixed_rollback(self):
        self.assertRaises(ValueError,self.purchase,cash=[self.pay(10),dict(account='unknown',amount=100)])
        b=self.state()
        self.assertEqual((len(b.lots),len(b.dues),b.bal[self.a]),(0,0,5000))
    def test_payment_dates(self):
        i=self.purchase(cash=[self.pay(200),self.pay(300,paidOn='1406/01/03')])
        self.assertEqual((self.state().dues[i]['left'],self.state().bal[self.a]),(800,4800))
        self.dt='1406/01/03'
        self.assertEqual((self.state().dues[i]['left'],self.state().bal[self.a]),(500,4500))
    def test_payment_conflict(self):
        i=self.purchase(cash=[self.pay(100,paidOn='1406/01/03')])
        self.add('money',account=self.a,action='پرداخت',party='vendor',amount=1000,alloc=[dict(target=i,amount=1000)])
        self.dt='1406/01/03'
        self.assertEqual(exposure(self.state())[:2],[0,100])
    def rule(self,target,expr,**kw):
        x=dict(start=self.dt,end=self.dt,target=target,expr=expr,version=formula.versions(self.d)[-1][0],**kw)
        pair=api(self.d,'m','formula',x)
        api(self.d,'m','formula',dict(x,activate=True,pair=pair))
        return pair
    def test_percentage(self):
        self.purchase()
        i=self.add('sale',party='c',lines=[self.item(5,200)])
        self.assertEqual(self.rule('margin','سود / فروش × ۸۰'),['50.00٪','40.00٪'])
        self.rule('projectMargin','سود / فروش * 60',project=i)
        self.rule('percent:سهم','کالا / فروش * 100')
        self.rule('expense','هزینه / فروش * 70')
        for section in ('home','report','weekly','projects'):
            x=api(self.d,'m','view',dict(start=self.dt,end=self.dt,section=section))
            expected='30.00٪' if section=='projects' else '40.00٪'
            self.assertEqual(x['chart'][0][-1],expected)
            if section=='home':self.assertEqual(x['margin'],expected)
            if section=='report':
                self.assertIn(['سهم','50.00٪'],x['cards'])
                self.assertIn(['درصد هزینه','35.00٪'],x['cards'])
                self.assertEqual(x['tables'][-1]['rows'][2][1],expected)
            if section=='projects':self.assertEqual(x['tables'][0]['rows'][0][9],expected)
        self.assertEqual(view(self.d,'m','home',self.dt,self.dt,version=0)['margin'],'50.00٪')
        self.assertEqual(self.rule('margin',formula.MARGIN)[1],'50.00٪')
    def test_percent_reject(self):
        self.assertRaises(ValueError,self.rule,'margin',formula.MARGIN)
        self.assertRaises(ValueError,self.rule,'percent:سهم','فروش')
        self.assertEqual(len(formula.versions(self.d)),1)
    def edited(self,i,**changes):
        doc=self.state().docs[i]
        return dict(doc,lines=[dict(doc['lines'][0],**changes)])
    def test_revise_used_fifo(self):
        i=self.purchase()
        s=self.add('sale',party='buyer',lines=[self.item(6,200)])
        old=self.state()
        self.dt='1406/01/10'
        x=self.edited(i,price=120)
        x['date']='1406/01/01'
        r=api(self.d,'s','review',dict(replacement=i,after=x))
        self.assertEqual(r['changed'][0][1:],[600,720,600,480])
        self.dt=x['date']
        self.decision(kind='replace',ref=i,after=x)
        b=self.state()
        self.assertEqual((project(b,s)[5],situation(b)[1][1],b.dues[i]['left']),(720,480,1200))
        self.assertEqual(b.issues,old.issues)
        self.assertEqual(self.d.execute('select count(*) from events where kind="revision"').fetchone()[0],1)
    def test_reduce_allocated(self):
        i=self.purchase()
        k=self.add('money',action='پرداخت',account=self.a,party='vendor',amount=900,alloc=[dict(target=i,amount=900)])
        self.decision(kind='replace',ref=i,after=self.edited(i,price=70))
        b=self.state()
        self.assertEqual((b.flows[k]['left'],b.dues[i]['left'],b.bal[self.a]),(200,0,4100))
        self.assertEqual(b.links,[[k,i,700]])
        self.assertEqual(exposure(b)[:2],[0,200])
        self.assertRaises(ValueError,self.add,'allocate',ref=k,alloc=[dict(target=i,amount=1)])
    def test_revise_sale_reuses_fifo(self):
        self.purchase()
        i=self.add('sale',party='p',lines=[self.item(2,200)],cash=self.pay(200))
        self.decision(kind='replace',ref=i,after=self.edited(i,price=250,qty=3))
        b=self.state()
        self.assertEqual((len(b.projects),len(b.issues),b.dues[i]['left'],b.bal[self.a]),(1,1,550,5200))
        self.assertEqual(project(b,i)[5],300)
    def test_invalid_revision(self):
        i=self.purchase()
        self.add('sale',party='p',lines=[self.item(7,200)])
        for changes in [dict(qty=3),dict(service=True),dict(name='changed')]:
            self.assertRaises(ValueError,self.decision,kind='replace',ref=i,after=self.edited(i,**changes))
        self.assertRaises(ValueError,self.add,'revision',ref=i,after=self.edited(i,price=1))
        self.assertEqual(situation(self.state())[1][1],300)
    def test_cheque_details(self):
        i=self.purchase(cash=self.pay(300,method='چک',number='101',due='1406/01/10',bank='mock',tracking='test'))
        row=view(self.d,'m','cash',self.dt,self.dt)['tables'][2]['rows'][0]
        self.assertEqual((row[6],row[7],row[8],row[11],row[15]),('mock','bank','actor',self.dt,'test'))
        self.assertEqual(api(self.d,'s','meta',{})['obligations'][0]['amount'],'700')
        self.add('cheque',action='پاس',ref=i+'/cash')
        self.assertEqual(view(self.d,'m','cash',self.dt,self.dt)['tables'][2]['rows'][0][14],self.dt)
    def test_review_after_movement(self):
        i=self.purchase()
        x=dict(kind='replace',date=self.dt,reason='test',ref=i,after=self.edited(i,price=140))
        r=workflow(self.d,'s','ask',x)
        initial=api(self.d,'m','decisionPreview',dict(id=r))
        self.assertRaises(ValueError,api,self.d,'s','decisionPreview',dict(id=r))
        project_id=self.add('sale',party='buyer',lines=[self.item(3,200)])
        self.assertRaises(ValueError,workflow,self.d,'m','accept',dict(id=r,ledger=initial['ledger']))
        fresh=api(self.d,'m','decisionPreview',dict(id=r))
        self.assertEqual(fresh['changed'][0][1:],[300,420,300,180])
        workflow(self.d,'m','accept',dict(id=r,ledger=fresh['ledger']))
        self.assertEqual(project(self.state(),project_id)[5],420)
        self.assertEqual(situation(self.state())[1][1],980)
    def test_date_correction(self):
        self.dt='1406/01/03'
        i=self.purchase()
        a=self.edited(i,price=130)
        self.dt=a['date']='1406/01/02'
        self.decision(kind='replace',ref=i,after=a)
        self.assertEqual(situation(Book(docs(self.d,self.dt),self.dt))[1][1],1300)
        self.assertFalse(Book(docs(self.d,'1406/01/01'),'1406/01/01').lots)
    def test_no_stale_revision(self):
        i=self.purchase()
        a=self.edited(i,price=150)
        self.decision(kind='replace',ref=i,after=a)
        self.assertRaises(ValueError,workflow,self.d,'s','ask',dict(kind='replace',reason='old',date=self.dt,ref=i,base=None,after=a))
        self.assertEqual(situation(self.state())[1][1],1500)
    def test_revision_with_partial_and_returns(self):
        i=self.purchase()
        self.decision(kind='return',ref=self.firstline(i),qty=1)
        self.decision(kind='replace',ref=i,after=self.edited(i,price=150))
        self.assertEqual(self.state().dues[i]['left'],1350)
        self.assertEqual(situation(self.state())[1][1],1350)
    def test_revised_cheque_cannot_disappear(self):
        i=self.purchase(cash=self.pay(200,method='چک',number='a',due=self.dt))
        self.add('cheque',ref=i+'/cash',action='پاس')
        x=self.edited(i,price=120)
        x.pop('cash')
        self.assertRaises(ValueError,self.decision,kind='replace',ref=i,after=x)
        self.assertEqual(self.state().bal[self.a],4800)
    def test_percent_export(self):
        self.purchase()
        self.add('sale',party='c',lines=[self.item(1,200)])
        self.rule('margin','سود / فروش * 75')
        v=dict(section='report',start=self.dt,end=self.dt,index=-1)
        raw=api(self.d,'m','excel',v)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            xml=z.read('xl/worksheets/sheet1.xml').decode()
            self.assertIn('37.50٪',xml)
        self.assertEqual(api(self.d,'m','view',dict(v,version=0))['cards'][2][1],'50.00٪')
