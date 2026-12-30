"""Local persistence, role checks, append-only decisions, backups."""
from domain import *
import json,sqlite3,secrets,hmac,hashlib,os,ctypes,time
from pathlib import Path
from datetime import datetime,timezone
from contextlib import closing
def encode(v):return json.dumps(v,ensure_ascii=False,default=str,separators=(',',':'))
def stamp():return datetime.now(timezone.utc).isoformat()
def open_db(path):
    d=sqlite3.connect(path,timeout=12);d.row_factory=sqlite3.Row
    d.execute('pragma foreign_keys=on');d.execute('pragma journal_mode=wal')
    return d
def migrate(d):
    version=d.execute('pragma user_version').fetchone()[0]
    if version==2:return
    if version==1:
        d.executescript('BEGIN IMMEDIATE; CREATE TABLE disabled(name TEXT PRIMARY KEY REFERENCES users(name)); INSERT INTO migration VALUES(2,CURRENT_TIMESTAMP); PRAGMA user_version=2; COMMIT;')
        return
    check(version==0,'نسخه پایگاه پشتیبانی نمی‌شود')
    d.executescript("""BEGIN IMMEDIATE;
    CREATE TABLE users(name TEXT PRIMARY KEY,role TEXT CHECK(role IN ('manager','staff')),salt BLOB NOT NULL,verifier BLOB NOT NULL);
    CREATE TABLE events(seq INTEGER PRIMARY KEY,id TEXT UNIQUE NOT NULL,actor TEXT REFERENCES users(name),request TEXT UNIQUE NOT NULL,effect TEXT NOT NULL,kind TEXT NOT NULL,body TEXT NOT NULL,stamp TEXT NOT NULL);
    CREATE TABLE workflow(seq INTEGER PRIMARY KEY,id TEXT UNIQUE,actor TEXT REFERENCES users(name),action TEXT,ref TEXT,body TEXT,stamp TEXT);
    CREATE TABLE outbox(id TEXT PRIMARY KEY,status TEXT DEFAULT 'local');
    CREATE TABLE snapshots(id TEXT PRIMARY KEY,stamp TEXT,state TEXT,attempts INTEGER DEFAULT 0);
    CREATE TABLE archive(hash TEXT,sheet TEXT,n INTEGER,body TEXT,flag TEXT,PRIMARY KEY(hash,sheet,n));
    CREATE TABLE migration(version INTEGER PRIMARY KEY,applied TEXT);
    INSERT INTO migration VALUES(1,CURRENT_TIMESTAMP);
    PRAGMA user_version=1;
    COMMIT;""")
    for table in ['events','workflow','archive']:
        for op in ['UPDATE','DELETE']:
            d.execute(f"CREATE TRIGGER protect_{table}_{op} BEFORE {op} ON {table} BEGIN SELECT RAISE(ABORT,'immutable'); END")
    migrate(d)
def role(d,user):
    check(not d.execute('select 1 from disabled where name=?',(user,)).fetchone(),'حساب غیرفعال است')
    row=d.execute('select role from users where name=?',(user,)).fetchone()
    check(row,'ورود لازم است');return row[0]
def manager(d,user):check(role(d,user)=='manager','فقط مدیر')
def verifier(p,salt):return hashlib.pbkdf2_hmac('sha256',p.encode(),salt,600000)
def create_user(d,name,p,actor=None):
    name=clean(name);check(name and len(p)>=12 and len(p)<=256,'نام و گذرواژه حداقل ۱۲ نویسه لازم است')
    with d:
        d.execute('begin immediate')
        if actor:manager(d,actor)
        else:check(not d.execute('select 1 from users').fetchone(),'مدیر قبلاً ایجاد شده است')
        salt=secrets.token_bytes(24)
        d.execute('insert into users values(?,?,?,?)',(name,'staff' if actor else 'manager',salt,verifier(p,salt)))
        audit(d,actor or name,'ایجاد کاربر',name,{})
def login(d,name,p):
    row=d.execute('select * from users where name=?',(clean(name),)).fetchone()
    val=verifier(p,row['salt'] if row else bytes(24))
    check(row and hmac.compare_digest(row['verifier'],val),'نام کاربری یا رمز صحیح نیست')
    role(d,row['name'])
    return row['name']
def audit(d,user,action,ref,body):
    i=uid();d.execute('insert into workflow(id,actor,action,ref,body,stamp) values(?,?,?,?,?,?)',(i,user,action,ref,encode(body),stamp()))
    d.execute('insert into outbox(id) values(?)',(i,));return i
def docs(d,until='1499/12/30'):
    a=[dict(json.loads(r['body']),id=r['id'],actor=r['actor'],seq=r['seq']) for r in d.execute('select * from events order by seq')]
    void={x['ref'] for x in a if x['kind']=='void' and x['date']<=until}
    revisions={r['ref']:dict(r['after'],revision=r['id'],revisionSeq=r['seq']) for r in a if r['kind']=='revision' and r['date']<=until}
    return [revisions.get(x['id'],x) for x in a if x['kind'] not in ('void','revision') and x['id'] not in void and revisions.get(x['id'],x)['date']<=until]
def prepare(data):
    x={k:v for k,v in data.items() if k not in ('revision','revisionSeq','actor','_digest')};x['date']=clean(x['date']);day(x['date'])
    x['id']=uid()
    for k in ['expenses','lines','alloc']:
        x[k]=[dict(a,id=uid()) for a in x.get(k,[])]
    return x
def post(d,user,data,request):
    role(d,user);check(request and len(request)<100,'شناسه درخواست نامعتبر')
    with d:
        d.execute('begin immediate')
        digest=hashlib.sha256(json.dumps(data,sort_keys=True,default=str).encode()).hexdigest()
        old=d.execute('select id,actor,body from events where request=?',(request,)).fetchone()
        if old:check(old['actor']==user and json.loads(old['body']).get('_digest')==digest,'کلید درخواست تکراری');return old['id']
        x=prepare(data);x['_digest']=digest;kind=x['kind']
        if kind=='buy':check(not any(l.get('project') for l in x['lines']),'هزینه مستقیم را در پروژه ثبت کنید')
        if kind in ['open','account']:manager(d,user)
        check(kind not in ['void','return','revision','replace'],'برگشت نیازمند درخواست مدیر است')
        check(not x.get('approved'),'درخواست نامعتبر')
        return persist(d,user,x,request)
def persist(d,user,x,request):
    i=x['id'];x['seq']=d.execute('select coalesce(max(seq),0)+1 from events').fetchone()[0]
    before=docs(d)
    if x['kind']=='void':check(any(a['id']==x['ref'] for a in before),'سند قبلاً باطل شده است')
    if x['kind']=='sale' and not x.get('code'):
        x['code']=('KG' if x.get('formal')=='رسمی' else 'FK')+'-'+x['date'][:4]+'-'+str(x['seq']).zfill(3)
    if x['kind']=='sale':
        for r in d.execute("select body from events where kind='sale' and id not in (select json_extract(body,'$.ref') from events where kind='void')"):
            check(key(json.loads(r[0])['code'])!=key(x['code']),'کد پروژه تکراری است؛ از فهرست پروژه‌ها باز کنید')
    if x['kind'] in ['buy','sale','delivery','out','fh','resolve','open','price']:
        check(not any(e['date']>x['date'] and e['kind'] in ['out','sale','fh','resolve','delivery','return'] for e in before),'تاریخ پیش از گردش قطعی است؛ ابتدا اسناد وابسته را بررسی کنید')
    d.execute('insert into events(id,actor,request,effect,kind,body,stamp) values(?,?,?,?,?,?,?)',(i,user,request,day(x['date']).isoformat(),x['kind'],encode(x),stamp()))
    book=Book(docs(d),'1499/12/29')
    if x['kind']=='void':
        prev=Book(before,'1499/12/29')
        for j,m in prev.issues.items():
            if j in book.issues:check(m['parts']==book.issues[j]['parts'],'ابتدا گردش وابسته را اصلاح کنید')
    d.execute('insert into outbox(id) values(?)',(i,))
    return i
def correction(d,ref,data):
    existing=docs(d)
    old=next((r for r in existing if r['id']==ref),None)
    check(old and data['kind']==old['kind'] and old['kind'] in ('buy','sale'),'مرجع اصلاح معتبر نیست')
    y=prepare(data)
    check(y['date'][:4]==old['date'][:4],'تغییر سال مالی نیازمند برگشت مستند است')
    y.update(id=ref,seq=old['seq'],actor=old['actor'],revisionSeq=d.execute('select coalesce(max(seq),0)+1 from events').fetchone()[0])
    for group in ('lines','expenses'):
        valid={l['id'] for l in old.get(group,[])}
        for src,l in zip(data.get(group,[]),y[group]):
            if src.get('id'):
                check(src['id'] in valid,'شناسه ردیف تکراری یا متعلق به سند دیگری است')
                l['id']=src['id'];valid.remove(l['id'])
    if y['kind']=='buy':
        check(not any(l.get('project') for l in y['lines']),'هزینه مستقیم را در پروژه ثبت کنید')
    elif not y.get('code'):y['code']=old['code']
    if isinstance(old.get('cash'),dict) and isinstance(y.get('cash'),list) and len(y['cash'])==1:y['cash']=y['cash'][0]
    end=max([y['date']]+[a['date'] for a in existing])
    before=Book(existing,end)
    try:
        after=Book([y if a['id']==ref else a for a in existing],end)
        full=Book([y if a['id']==ref else a for a in existing],'1499/12/29')
    except KeyError:raise ValueError('ابتدا رسید، چک یا تخصیص وابسته را اصلاح کنید')
    for k,issue in before.issues.items():
        if issue['doc']==ref:continue
        check(k in after.issues and after.issues[k]['parts']==issue['parts'],'مقدار مصرف‌شده یا ترتیب خروج وابسته تغییر می‌کند؛ ابتدا برگشت ثبت کنید')
    for k,c in Book(existing,'1499/12/29').cheques.items():
        if k.startswith(ref+'/'):
            check(k in full.cheques and all(c.get(z)==full.cheques[k].get(z) for z in ('amount','no','due','issued','party','account','state','sign')),'ابتدا وضعیت چک وابسته را تعیین کنید')
    check(not old.get('cash') or key(y.get('party'))==key(old.get('party')),'طرف وجه مرتبط نباید بدون برگشت عوض شود')
    return y,before,after
def workflow(d,user,action,x):
    role(d,user)
    with d:
        d.execute('begin immediate')
        if action=='draft':return audit(d,user,'پیش‌نویس',x.get('draft',''),x)
        if action=='ask':
            check(x.get('reason') and x['kind'] in ['void','return','replace'],'نوع یا دلیل اصلاح لازم است')
            if x['kind']=='replace':
                x=dict(x,before=next((a for a in docs(d) if a['id']==x['ref']),None))
                check(x['before'] and x['before']['kind']==x['after']['kind'] and x['after']['kind'] in ['buy','sale'],'مرجع ویرایش نامعتبر')
                check(x['after']['date']==x['date'],'تاریخ اصلاح نامعتبر')
                check(x.get('base',x['before'].get('revision'))==x['before'].get('revision'),'نسخه سند تغییر کرده است')
                y,_,_=correction(d,x['ref'],x['after'])
                x['after']=y
                x['ledger']=y['revisionSeq']-1
            return audit(d,user,'درخواست',x.get('ref',''),x)
        manager(d,user);check(action in ['accept','reject'],'تصمیم نامعتبر')
        r=d.execute("select * from workflow where id=? and action='درخواست'",(x['id'],)).fetchone()
        check(r and not d.execute("select 1 from workflow where ref=? and action in ('قبول','رد')",(x['id'],)).fetchone(),'درخواست بسته یا نامعتبر')
        body=json.loads(r['body']);result=None
        if action=='accept':
            if body['kind']=='replace':
                ref=body['ref']
                current=next((v for v in docs(d) if v['id']==ref),None)
                check(current and current==body['before'],'نسخه سند تغییر کرده است')
                ledger=d.execute('select max(seq) from events').fetchone()[0]
                check(x.get('ledger',body.get('ledger'))==ledger,'دفتر تغییر کرده است؛ پیش‌نمایش را دوباره باز کنید')
                new=body['after']
                if ledger!=body.get('ledger'):
                    proposal=dict(new)
                    for group in ('lines','expenses'):
                        originals={l['id'] for l in current.get(group,[])}
                        proposal[group]=[dict(l,id=l['id'] if l['id'] in originals else None) for l in new.get(group,[])]
                    new,_,_=correction(d,ref,proposal)
                if key(current.get('party'))!=key(new.get('party')) and new['date']==current['date'] and not any(part[0] in {l['id'] for l in current['lines']} for issue in Book(docs(d),'1499/12/29').issues.values() for part in issue['parts']):
                    persist(d,user,prepare(dict(kind='void',date=body['date'],ref=ref,reason=body['reason'])),'reverse-'+x['id'])
                    body=new
                else:
                    body=dict(kind='revision',date=new['date'],after=new,ref=ref,reason=body['reason'])
            result=persist(d,user,prepare(body),'decision-'+x['id'])
        return audit(d,user,'قبول' if result else 'رد',x['id'],dict(request=body,document=result,reason=x.get('reason')))
def protect(data,reverse=False):
    # Windows DPAPI is scoped to the current Windows profile.
    if os.name!='nt':
        raise ValueError('پشتیبان رمزگذاری‌شده نیازمند ویندوز است')
    from ctypes import wintypes as w
    class Blob(ctypes.Structure):
        _fields_=[('length',w.DWORD),('data',ctypes.c_void_p)]
    buf=ctypes.create_string_buffer(data);src=Blob(len(data),ctypes.addressof(buf));out=Blob()
    fn=ctypes.windll.crypt32.CryptUnprotectData if reverse else ctypes.windll.crypt32.CryptProtectData
    check(fn(ctypes.byref(src),None,None,None,None,1,ctypes.byref(out)),'خطای حفاظت ویندوز')
    try:return ctypes.string_at(out.data,out.length)
    finally:ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(out.data))
def backup(d,folder):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    i=datetime.now().strftime('%Y%m%d-%H%M%S-')+uid()[:8]
    f=folder/(i+'.sqlite');out=folder/(i+'.dpapi')
    with closing(sqlite3.connect(f)) as b:
        d.backup(b)
        check(b.execute('pragma integrity_check').fetchone()[0]=='ok' and not b.execute('pragma foreign_key_check').fetchall(),'پشتیبان نامعتبر')
    raw=f.read_bytes();out.write_bytes(protect(raw))
    check(protect(out.read_bytes(),True)==raw,'کنترل بازیابی ناموفق')
    with d:d.execute("insert into snapshots(id,stamp,state) values(?,?,'awaiting_destination')",(i,stamp()))
    return i
def restore_test(src,dest):
    raw=protect(Path(src).read_bytes(),True)
    with Path(dest).open('xb') as f:f.write(raw)
    with closing(sqlite3.connect(dest)) as c:check(c.execute('pragma integrity_check').fetchone()[0]=='ok','بازیابی ناموفق')
