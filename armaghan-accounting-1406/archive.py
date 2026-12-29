"""Read local XLSX archives without executing formulas or following links."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as E
from xml.sax.saxutils import escape
import hashlib,re,io,json
def scan(path):
    data=Path(path).read_bytes();h=hashlib.sha256(data).hexdigest()
    z=ZipFile(io.BytesIO(data))
    def xml(n):return E.fromstring(z.read('xl/'+n))
    def text(r):return ''.join(t.text or '' for t in r.findall('.//{*}t'))
    strings=[text(a) for a in xml('sharedStrings.xml')] if 'xl/sharedStrings.xml' in z.namelist() else []
    rel={r.get('Id'):r.get('Target') for r in xml('_rels/workbook.xml.rels')}
    for sheet in xml('workbook.xml').find('{*}sheets'):
        name=sheet.get('name');p=rel[next(v for k,v in sheet.attrib.items() if k.endswith('}id'))]
        seen=set()
        with z.open(p.lstrip('/') if p.startswith('/') else 'xl/'+p) as f:
            for _,r in E.iterparse(f):
                if not r.tag.endswith('}row'):continue
                cells={};flags=set()
                for c in r.findall('{*}c'):
                    v=c.findtext('{*}v');t=c.get('t','n');a=c.find('{*}f')
                    if t=='s':v=strings[int(v)]
                    if t=='inlineStr':v=text(c)
                    if a is not None and not v:flags.add('نتیجه نامعلوم')
                    if t=='e' or (a is not None and '#REF!' in (a.text or '')):flags.add('خطای اکسل')
                    if v or a is not None:cells[re.sub('[0-9]','',c.get('r'))]=[v,t,a is not None]
                if cells:
                    body=json.dumps(cells,ensure_ascii=False)
                    if body in seen:flags.add('تکرار احتمالی')
                    seen.add(body)
                    yield h,name,int(r.get('r')),body,'، '.join(flags)
                r.clear()
def stage(d,path):
    count=0
    with d:
        for h,s,n,b,f in scan(path):
            if not count and d.execute('select 1 from archive where hash=?',(h,)).fetchone():return h,0
            d.execute('insert into archive values(?,?,?,?,?)',(h,s,n,b,f));count+=1
    return h,count
def preview(d):
    rows=[];catalog={};people=set()
    latest=d.execute('select hash from archive order by rowid desc limit 1').fetchone()
    if not latest:return rows,catalog,[]
    for s,n,b,f in d.execute('select sheet,n,body,flag from archive where hash=?',(latest[0],)):
        name=' '.join(s.split());c=json.loads(b)
        def v(k):return c.get(k,[None])[0] or ''
        if n<2:continue
        if name=='انبار و کد' and v('A') and v('B') and not c['B'][2]:
            catalog.setdefault(v('B'),v('A'))
        if name=='بدهی و خرید' and v('B') and v('D') and v('H'):people.add(v('D'))
        if name=='فروش' and v('B') and v('C') and v('A'):people.add(v('A'))
        def append(kind,label,x,y=''):
            rows.append([s,n,kind,label,x or 'نامشخص',y,f or 'تأیید نشده'])
        if name=='بانک' and v('J'):append('حساب',v('J'),v('K'))
        if name=='بدهی و خرید':
            if v('S'):append('فروشنده',v('S'),v('X'))
            if v('F') and v('H') and v('O')!='0':append('انبار',v('F'),v('O'),v('I'))
        if name=='ریز پروژه' and n>5 and v('D'):append('مشتری',v('B')+' '+v('D'),v('L'))
        if f or any(a in b for a in ['چک','سرمایه','FH']):append('بررسی',v('C') or v('B'),v('E'))
    return rows,catalog,sorted(people)
def xlsx(header,rows):
    data=io.BytesIO()
    with ZipFile(data,'w',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        def rel(t,p):return f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/{t}" Target="{p}"/></Relationships>'
        z.writestr('_rels/.rels',rel('officeDocument','xl/workbook.xml'))
        z.writestr('xl/_rels/workbook.xml.rels',rel('worksheet','worksheets/sheet1.xml'))
        ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
        z.writestr('xl/workbook.xml',f'<workbook xmlns="{ns}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="گزارش" sheetId="1" r:id="rId1"/></sheets></workbook>')
        def cell(v):
            if type(v)==int and abs(v)<10**15:return f'<c><v>{v}</v></c>'
            return '<c t="inlineStr"><is><t>'+escape(str(v if v is not None else 'نامشخص'))+'</t></is></c>'
        z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="{ns}"><sheetViews><sheetView rightToLeft="1" workbookViewId="0"/></sheetViews><sheetData>'+''.join('<row>'+''.join(map(cell,r))+'</row>' for r in [header]+rows)+'</sheetData></worksheet>')
    return data.getvalue()
