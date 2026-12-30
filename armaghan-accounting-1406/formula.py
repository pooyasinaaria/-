"""Versioned, dimension-checked report arithmetic. No execution of user code."""
import ast,re,json
from decimal import Decimal as D,DecimalException
from domain import check,rial
from storage import audit,manager

DEFAULT='فروش - کالا - مستقیم - عمومی - دستی - مالی'
NAMES=DEFAULT.split(' - ')
def evaluate(expr,values):
    check(isinstance(expr,str) and 0<len(expr)<=240,'طول فرمول معتبر نیست')
    expr=expr.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹×÷−٪','0123456789*/-%'))
    check(re.fullmatch(r'[آ-ی۰-۹0-9.+*/%() -]+',expr),'کاراکتر غیرمجاز')
    expr=re.sub(r'(\d+(?:\.\d+)?)%',r'(\1/100)',expr)
    try:
        root=ast.parse(expr.strip(),mode='eval').body
        def visit(n):
            if isinstance(n,ast.Name):
                check(n.id in values,'متغیر ناشناس یا وابستگی دوری')
                check(values[n.id] is not None,'اطلاعات ناقص است')
                return D(values[n.id]),1
            if isinstance(n,ast.Constant) and type(n.value) in (int,float):
                return D(ast.get_source_segment(expr.strip(),n)),0
            if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):
                x,u=visit(n.operand);return -x,u
            check(isinstance(n,ast.BinOp),'فقط عملیات حسابی مجاز است')
            a,u=visit(n.left);b,v=visit(n.right)
            if isinstance(n.op,(ast.Add,ast.Sub)):
                check(u==v,'واحدها همسان نیستند')
                return (a+b if isinstance(n.op,ast.Add) else a-b),u
            if isinstance(n.op,ast.Mult):return a*b,u+v
            check(isinstance(n.op,ast.Div) and b,'تقسیم نامعتبر یا مخرج صفر')
            return a/b,u-v
        x,u=visit(root)
        check(u==1 and abs(x)<10**19,'نتیجه باید مبلغ ریال معتبر باشد')
        return rial(x)
    except (DecimalException,SyntaxError,RecursionError):raise ValueError('عبارت نامعتبر')
def versions(d):
    return [[0,DEFAULT,'پایه','','net']]+[[r['seq'],json.loads(r['body'])['new'],r['actor'],r['stamp'],json.loads(r['body']).get('target','net')] for r in d.execute("select * from workflow where action='فرمول' order by seq")]
PROJECT='فروش - کالا - مستقیم'
def rules(d,version=None):
    config={'net':DEFAULT,'project':PROJECT}
    for row in d.execute("select seq,body from workflow where action='فرمول' order by seq"):
        if version is not None and row[0]>version:break
        change=json.loads(row[1]);config[change.get('target','net')]=change['new']
    return config
def project_values(r):
    return dict(zip(['فروش','کالا','مستقیم','کمیسیون','وصول','مانده'],[r[j] for j in [4,5,6,7,10,11]]))
def save(d,user,x,values):
    manager(d,user)
    with d:
        d.execute('begin immediate')
        seq,old,*_=versions(d)[-1]
        check(seq==x['version'],'نسخه تغییر کرده است')
        new=x['expr']
        target=x.get('target','net')
        check(target in ('net','project') or re.fullmatch(r'custom:[آ-ی ]{2,40}',target),'نام شاخص نامعتبر')
        old=rules(d).get(target)
        env=values if isinstance(values,dict) else dict(zip(NAMES,values))
        pair=[evaluate(old,env) if old else None,evaluate(new,env)]
        if x.get('activate'):
            check(pair==x.get('pair'),'پیش‌نمایش تغییر کرده است')
            audit(d,user,'فرمول','',dict(old=old,new=new,target=target,pair=pair,start=x['start'],end=x['end']))
        return pair
