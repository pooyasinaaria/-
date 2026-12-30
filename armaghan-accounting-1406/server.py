"""Loopback-only service. No remote endpoints."""
from storage import *
from reports import view,metrics,diff,formula,project,situation,exposure
from archive import stage,preview,xlsx
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from http.cookies import SimpleCookie
import threading,webbrowser,sys
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('APP_DATA',ROOT/'private')).resolve()
DB=DATA/'office.sqlite'
BACKUPS=DATA/'backups'
sessions={};attempts=[];lock=threading.RLock()
def metadata(d,user):
    a=docs(d);b=Book(a,'1499/12/29')
    _,sku,people=preview(d)
    products={key(k):dict(name=k,code=v,unit='') for k,v in sku.items()}
    products.update(b.items)
    for k,a in b.items.items():a['stock']=fmtq(sum(size(l['free']) for l in b.lots.values() if l['item']==k))
    tasks=[dict(r) for r in d.execute("select * from workflow w where (actor=? and action='پیش‌نویس') or (?='manager' and action='درخواست' and not exists(select 1 from workflow j where j.ref=w.id and j.action in ('قبول','رد'))) order by seq desc",(user,role(d,user)))]
    def due_name(i,x):
        source=b.docs.get(x['ref'],{})
        return ' • '.join([b.people.get(x['party'],''),x['kind'],source.get('code') or source.get('external') or str(source.get('seq',i[:6])),x['date'],format(x['left'],',')])
    return dict(user=user,role=role(d,user),
        obligations=[dict(id=i,party=b.people.get(t['party'],''),sign=t['sign'],text=due_name(i,t),amount=str(t['left']),date=t['date']) for i,t in b.dues.items() if t['left']>0],
        credits={i:[b.people.get(f['party'],''),f['sign']] for i,f in b.flows.items() if f['valid'] and f['left']},
        investors=[[i,b.people[c['party']],c['start'],c['principal']] for i,c in b.contracts.items()],
        chequeInfo={i:dict(c,party=b.people.get(c['party'],''),accountName=b.accounts[c['account']]['name']) for i,c in b.cheques.items()},products=list(products.values()),people=sorted(set(people)|set(b.people.values())),
        accounts=[[i,x['name']+' • '+x.get('owner','')] for i,x in b.accounts.items()],
        projects=[[i,x['code']] for i,x in b.projects.items()],
        lines=[[i,str(b.docs[x['doc']]['seq'])+' • '+b.items.get(x.get('item'),{}).get('name','خدمت')+' • '+fmtq(x['qty'])] for i,x in b.lineinfo.items()],
        lots=[[i,b.items[l['item']]['name']+' • '+l['date']+' • '+fmtq(l['qty']-l['priced'])] for i,l in b.lots.items() if l['priced']<l['qty']],
        dues=[[i,b.people.get(x['party'],'')+' • '+x['kind']+' • '+str(x['left'])+' • '+i[:7]] for i,x in b.dues.items() if x['left']>0],
        flows=[[i,b.people.get(x['party'],'')+' • '+str(x['left'])] for i,x in b.flows.items() if x['left'] and x['valid']],
        checks=[[i,x['no']+' • '+x['state']] for i,x in b.cheques.items() if x['state'] in ['در جریان','واگذار شده','ضمانت']],
        contracts=[[i,b.people[x['party']]+' • '+x['start']+' • '+i[:6]] for i,x in b.contracts.items()],
        holds=[[i,b.items[x['item']]['name']+' • '+b.people.get(x['party'],'')] for i,x in b.issues.items() if x['kind'] in ['امانی','در انتظار'] and x['parts']],tasks=tasks)
def api(d,u,action,x):
    role(d,u)
    if action=='meta':
        info=metadata(d,u)
        info['versions']=formula.versions(d);info['rules']=formula.rules(d)
        info['last']=d.execute('select max(stamp) from snapshots').fetchone()[0]
        info['fh']=[[a['id'],a.get('party','')+' • '+a.get('code','')+' • '+str(a.get('amount',''))] for a in docs(d) if a['kind']=='fh']
        info['sales']=[[a['id'],a['code'],a.get('party',''),a['date']] for a in docs(d) if a['kind']=='sale']
        return info
    if action=='formula':
        manager(d,u)
        check(day(x['end'])>=day(x['start']),'بازه نامعتبر')
        def snap(s):return metrics(Book(docs(d,s),s))[0]
        if x.get('target') in ('project','projectMargin'):
            b=Book(docs(d,x['end']),x['end'])
            check(x.get('project') in b.projects,'پروژه نمونه را از بازه انتخاب کنید')
            return formula.save(d,u,x,formula.project_values(project(b,x['project'])))
        return formula.save(d,u,x,diff(snap(x['end']),snap(jal(day(x['start'])-timedelta(days=1)))))
    if action=='access':
        manager(d,u);name=x['name'];op=x['op']
        check(name!=u and d.execute('select 1 from users where name=?',(name,)).fetchone(),'کاربر دیگری انتخاب کنید')
        with d:
            if op=='غیرفعال':d.execute('insert or ignore into disabled values(?)',(name,))
            elif op=='فعال':d.execute('delete from disabled where name=?',(name,))
            elif op in ('manager','staff'):d.execute('update users set role=? where name=?',(op,name))
            else:
                check(op=='رمز' and 12<=len(x['password'])<=256,'رمز حداقل ۱۲ نویسه')
                salt=secrets.token_bytes(24)
                d.execute('update users set salt=?,verifier=? where name=?',(salt,verifier(x['password'],salt),name))
            audit(d,u,'دسترسی',name,dict(operation=op))
        for k in list(sessions):
            if sessions[k][0]==name:del sessions[k]
        return 'تغییر ثبت شد'
    if action=='user':create_user(d,x['name'],x['password'],u);return 'کاربر ایجاد شد'
    if action=='backup':manager(d,u);return backup(d,BACKUPS)
    if action=='restore':
        manager(d,u);i=x['id'];check(d.execute('select 1 from snapshots where id=?',(i,)).fetchone(),'نسخه یافت نشد')
        restore_test(BACKUPS/(i+'.dpapi'),BACKUPS/('check-'+uid()+'.sqlite'));return 'نسخه جداگانه بازیابی و بررسی شد'
    if action in ['draft','ask','accept','reject']:return workflow(d,u,action,x)
    if action=='post':
        if x['data']['kind']=='open':manager(d,u);backup(d,BACKUPS)
        i=post(d,u,x['data'],x['request'])
        return dict(id=i,no=d.execute('select seq from events where id=?',(i,)).fetchone()[0])
    if action=='detail':
        row=d.execute('select body,actor,stamp from events where id=?',(x['id'],)).fetchone()
        check(row,'سند یافت نشد')
        latest=next((a for a in docs(d) if a['id']==x['id']),None)
        return dict(row,body=encode(latest) if latest else row['body'])
    if action=='decisionPreview':
        manager(d,u)
        r=d.execute("select body from workflow where id=? and action='درخواست'",(x['id'],)).fetchone()
        check(r,'درخواست وجود ندارد')
        req=json.loads(r[0])
        if req['kind']!='replace':return {}
        proposed=req['after']
        for field in ['expenses','lines']:
            old={l['id'] for l in req['before'].get(field,[])}
            for l in proposed.get(field,[]):
                if l.get('id') not in old:l.pop('id',None)
        result=api(d,u,'review',dict(replacement=req['ref'],after=proposed))
        result['ledger']=d.execute('select max(seq) from events').fetchone()[0]
        return result
    if action=='review':
        ref=x.get('replacement')
        if ref:x=x['after']
        y=prepare(x);y['seq']=d.execute('select coalesce(max(seq),0)+1 from events').fetchone()[0]
        check(y['kind'] not in ['void','return'],'درخواست مدیریت لازم است')
        if ref:y,before,b=correction(d,ref,x)
        else:
            b=Book(docs(d)+[y],y['date'])
            before=Book(docs(d),y['date'])
        def effects(book):
            r=metrics(book)[0];s=situation(book);z=exposure(book)
            return [s[0][1],s[1][1],z[0]+z[2],z[1]+z[3],r[7],r[8],r[6]]

        impact=diff(effects(b),effects(before))
        profit=project(b,y['id'])[4:10] if y['kind']=='sale' else []
        changed=[]
        if ref:
            for i in b.projects:
                if i in before.projects:
                    prev,new=project(before,i),project(b,i)
                    if prev[5:9]!=new[5:9]:changed.append([new[1],prev[5],new[5],prev[8],new[8]])
        return dict(changed=changed,impact=impact,profit=profit,total=b.dues.get(y['id'],{}).get('total'),left=b.dues.get(y['id'],{}).get('left'))
    if action in ['view','excel']:
        section=x['section']
        r=view(d,u,'report' if section in ['weekly','position'] else section,x['start'],x['end'],x.get('term',''),x.get('version'))
        if section=='position':r.update(cards=[],chart=[],tables=[r['tables'][1]])
        if action=='excel':
            t=r['tables'][int(x['index'])];return xlsx(t['head'],t['rows'])
        return r
    raise ValueError('عملیات نامعتبر')
class Handler(BaseHTTPRequestHandler):
    timeout=10
    def log_message(self,*a):pass
    def reply(self,x,status=200,mime='application/json',sid=None):
        if not isinstance(x,bytes):x=encode(x).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'; object-src 'none'")
        if sid!=None:self.send_header('Set-Cookie','office='+sid+'; Path=/; HttpOnly; SameSite=Strict')
        self.send_header('Content-Length',str(len(x)));self.end_headers();self.wfile.write(x)
    def do_GET(self):
        if self.headers.get('Host')!=self.server.local:return self.send_error(403)
        name=urlsplit(self.path).path
        assets={'/PAXIOM.png':'image/png','/modules.js':'text/javascript','/theme.css':'text/css'}
        if name=='/':
            import html
            signature=os.environ.get('PAXIOM_SIGNATURE','')
            page=(ROOT/'index.html').read_text(encoding='utf8').replace('__SIGNATURE__',html.escape(signature))
            return self.reply(page.encode(),mime='text/html')
        assets.update({'/ui/'+x+'.js':'text/javascript' for x in ['purchasing', 'sales', 'stock', 'bank', 'contacts', 'capital', 'reporting', 'admin']})
        if name in assets:return self.reply((ROOT/name[1:]).read_bytes(),mime=assets[name])
        if name not in ['/','/client.js','/office.css']:return self.send_error(404)
        self.reply((ROOT/('index.html' if name=='/' else name[1:])).read_bytes(),mime={'/':'text/html','/client.js':'text/javascript','/office.css':'text/css'}[name])
    def do_POST(self):
        if self.headers.get('Host')!=self.server.local or self.headers.get('Origin')!='http://'+self.server.local or self.headers.get('Content-Type')!='application/json':return self.send_error(403)
        try:
            n=int(self.headers['Content-Length']);check(0<n<=1000000,'اندازه نامعتبر')
            payload=json.loads(self.rfile.read(n));a=payload['action'];x=payload.get('data',{})
            cookie=SimpleCookie(self.headers.get('Cookie',''));sid=cookie['office'].value if 'office' in cookie else ''
            with lock,closing(open_db(DB)) as d:
                current=sessions.get(sid);user=current[0] if current and current[1]>time.time() else None
                if a=='init':return self.reply(dict(setup=not d.execute('select 1 from users').fetchone(),user=user))
                if a in ['login','setup']:
                    attempts[:]=[t for t in attempts if time.time()-t<60]
                    check(len(attempts)<8,'یک دقیقه صبر کنید');attempts.append(time.time())
                    if a=='setup':create_user(d,x['name'],x['password'])
                    user=login(d,x['name'],x['password']);attempts.clear();sid=secrets.token_hex(32);sessions[sid]=(user,time.time()+3600)
                    return self.reply(dict(user=user),sid=sid)
                if a=='logout':sessions.pop(sid,None);return self.reply({},sid='')
                if not user:return self.reply(dict(error='دوباره وارد شوید'),401)
                sessions[sid]=(user,time.time()+3600)
                if os.name=='nt' and not list(BACKUPS.glob(datetime.now().strftime('%Y%m%d')+'-*.dpapi')):backup(d,BACKUPS)
                result=api(d,user,a,x)
                self.reply(result,mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' if a=='excel' else 'application/json')
        except ValueError as e:self.reply(dict(error=str(e)),400)
        except sqlite3.IntegrityError:self.reply(dict(error='تکرار شناسه یا ارتباط نامعتبر'),400)
        except (TypeError,KeyError,IndexError,InvalidOperation,AttributeError,OverflowError):self.reply(dict(error='مرجع یا فیلد اجباری معتبر نیست'),400)
        except (OSError,sqlite3.Error):self.reply(dict(error='خطای فایل یا پایگاه؛ وضعیت نسخه پشتیبان و فضای دیسک را بررسی کنید'),500)
def main():
    DATA.mkdir(parents=True,exist_ok=True)
    with closing(open_db(DB)) as d:
        if d.execute('pragma user_version').fetchone()[0]==1:backup(d,BACKUPS)
        migrate(d)
        if os.name=='nt' and not list(BACKUPS.glob(datetime.now().strftime('%Y%m%d')+'-*.dpapi')):backup(d,BACKUPS)
        if '--stage' in sys.argv:
            i,n=stage(d,sys.argv[sys.argv.index('--stage')+1])
            print('rows added',n,'sheets',d.execute('select count(distinct sheet) from archive where hash=?',(i,)).fetchone()[0])
            backup(d,BACKUPS);return
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
        srv.local='127.0.0.1:'+str(srv.server_port)
        url='http://'+srv.local
        (DATA/'local.url.txt').write_text(url)
        print(url,flush=True)
        if '--quiet' not in sys.argv:threading.Thread(target=webbrowser.open,args=(url,),daemon=True).start()
        srv.serve_forever()
if __name__=='__main__':main()
