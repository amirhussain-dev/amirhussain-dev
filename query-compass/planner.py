import re,sqlite3
from pydantic import BaseModel,ConfigDict
from typing import Literal
class Plan(BaseModel):
    model_config=ConfigDict(extra='forbid')
    measure:Literal['revenue','orders','units']
    dimension:Literal['overall','region','product','month']
    year:int|None=None
    limit:int|None=None

def parse(text):
    words=set(re.findall('[a-z0-9]+',text.lower()))
    def pick(aliases):
        found=[k for k,v in aliases.items() if words.intersection(v.split())]
        return found[0] if len(found)==1 else None
    measure=pick({'revenue':'revenue income money amount','orders':'order orders transactions','units':'units quantity items'})
    dim=pick({'region':'regions region regional','product':'products product','month':'month months monthly','overall':'overall'})
    years=re.findall(r'\b(?:19|20)\d\d\b',text)
    top=re.search(r'\btop\s+(\d+)\b',text.lower())
    return measure,dim,int(years[0]) if len(years)==1 else None,int(top[1]) if top and 0<int(top[1])<=100 else None

def compile_query(plan,postgres=False):
    agg={'revenue':'SUM(amount)','orders':'COUNT(*)','units':'SUM(units)'}[plan.measure]
    dim={'region':'region','product':'product','overall':'','month':"to_char(ordered_at, 'YYYY-MM')" if postgres else 'substr(ordered_at,1,7)'}[plan.dimension]
    sql='SELECT '+(dim+' AS category, ' if dim else '')+agg+' AS '+plan.measure+' FROM orders'
    args=[]
    placeholder='%s' if postgres else '?'
    if plan.year:
        sql+=' WHERE ordered_at >= '+placeholder+' AND ordered_at < '+placeholder
        args.extend([f'{plan.year}-01-01',f'{plan.year+1}-01-01'])
    if dim:
        sql+=' GROUP BY 1 ORDER BY 2 DESC, 1'
        if plan.limit:
            sql+=' LIMIT '+placeholder
            args.append(plan.limit)
    return sql,args

def run(plan):
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE orders(ordered_at TEXT, region TEXT, product TEXT, amount REAL, units INTEGER)')
    db.executemany('INSERT INTO orders VALUES(?,?,?,?,?)',[
        ('2025-12-23','Dhaka','Tea',400,2),('2026-01-02','Sylhet','Tea',600,3),
        ('2026-01-07','Dhaka','Coffee',900,2),('2026-02-02','Dhaka','Tea',200,1)])
    cursor=db.execute(*compile_query(plan))
    result=[dict(zip([c[0] for c in cursor.description],row)) for row in cursor]
    db.close()
    return result
