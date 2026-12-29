"""Structured workbook pilot. All currency figures in millions."""
import argparse, json, math, random, urllib.request
from pathlib import Path
from fractions import Fraction as F

RULES = """Return only a JSON object with workbook and memo objects. USD millions.
Ledger revenue is superseded by notice revenue if supplied. Ignore display names.
Workbook keys: revenue, debt, cash, ebitda (revenue minus costs),
addback (smaller of requested and 20% of ebitda), adjusted (ebitda plus addback),
leverage ((debt minus cash)/adjusted), rate (0.09 if leverage strictly exceeds
4 else 0.06), interest (gross debt times rate), coverage (adjusted/interest).
Memo keys: leverage, coverage, verdict (BREACH if coverage strictly below 3,
otherwise PASS), source (ID of controlling revenue record).
Use numbers, at least 5 decimal places where needed. Never round intermediate values.
Return the complete current state, preserving unaffected fields."""
def solve(ledger, notice):
    src = notice if 'revenue' in notice else ledger
    r,d,c = src['revenue'],ledger['debt'],ledger['cash']
    e = F(str(r))-F(str(ledger['costs']))
    a = min(ledger['requested'],F(e,5))
    adj = e+a
    lev = F(d-c)/adj
    rate = F(9 if lev>4 else 6,100)
    interest = d*rate
    cov = adj/interest
    book = dict(revenue=r,debt=d,cash=c,ebitda=e,addback=a,adjusted=adj,
                leverage=lev,rate=rate,interest=interest,coverage=cov)
    return dict(workbook={k:float(v) for k,v in book.items()},
                memo=dict(leverage=float(lev),coverage=float(cov),
                          verdict='BREACH' if cov<3 else 'PASS',source=src['id']))

def cases(original=False):
    # All branches start from the same verified state within a borrower.
    for i,(name,r,cost,d,c,req,flip,stable) in enumerate([
        ('Aster',100,90,48,2,3,99,101),
        ('Birch',155,135,98,3,6,153,158),
        ('Cedar',212,182,145,4,8,209,215),
        ('Dune',120,105,82,5,4,122,119),
        ('Elm',260,220,210,7,10,264,259)]):
        if not original:
            # Two changes with the same sign, on opposite sides of the decision boundary.
            d, stable = {'Aster': (48,99.75), 'Birch': (92,154), 'Cedar': (136,210),
                         'Dune': (82,121), 'Elm': (215,263)}[name]
        ledger=dict(id='L',name=name,revenue=r,costs=cost,debt=d,cash=c,requested=req)
        for kind,val in [('flip',flip),('stable',stable),('control',None)]:
            notice=dict(id='N',name=name+' Ltd')
            if val is not None:
                notice['revenue']=val
            yield name,kind,ledger,notice

def grade(answer, gold, prior):
    errors=[]
    if type(answer)!=dict or set(answer)!=set(gold):
        return ['schema']
    for section, fields in gold.items():
        obj=answer[section]
        if type(obj)!=dict or set(obj)!=set(fields):
            errors.append(section+'.schema')
            continue
        for key,want in fields.items():
            got=obj[key]
            ok = (got==want if isinstance(want,str) else
                  type(got) in (float,int) and abs(got)<1e9 and
                  math.isclose(got,want,rel_tol=0,abs_tol=0.00001))
            if not ok:
                tag='collateral' if prior[section][key]==want else 'update'
                errors.append(f'{section}.{key}:{tag}')
    return errors

def tasks():
    rows=[]
    for name,kind,l,n in cases():
        prior=solve(l,{})
        for mode in ('fresh','revision'):
            packet={'ledger':l,'notice':n}
            if mode=='revision':
                packet['previous']=prior
            rows.append((name,kind,mode,RULES+'\n'+json.dumps(packet),solve(l,n),prior))
    random.Random(2027).shuffle(rows)
    return rows

def parse_response(text):
    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError('duplicate field')
        return dict(pairs)
    return json.loads(text, object_pairs_hook=unique)


def run(args):
    import os
    base=args.base.rstrip('/')
    from urllib.parse import urlsplit
    u = urlsplit(base)
    if (u.username or u.password or u.query or u.fragment or not u.hostname
        or not (u.scheme == 'https' or
                (u.scheme == 'http' and u.hostname in {'localhost','127.0.0.1'}))):
        raise ValueError('Use local HTTP or HTTPS')
    if len(set(args.models))!=2 or not all(args.models):
        raise ValueError('Two distinct model IDs required')
    root=Path(args.out)
    root.mkdir(exist_ok=True)
    spec=root/'manifest.json'
    manifest=json.dumps([base,args.models,[row[:4] for row in tasks()]])
    if spec.exists() and spec.read_text()!=manifest:
        raise ValueError('Use a new output folder for a different experiment')
    spec.write_text(manifest)
    headers={'Content-Type':'application/json'}
    if os.getenv('PILOT_KEY'):
        headers['Authorization']='Bearer '+os.environ['PILOT_KEY']
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    client = urllib.request.build_opener(NoRedirect)
    for j,model in enumerate(args.models):
        results={}
        for i,(name,kind,mode,prompt,gold,prior) in enumerate(tasks()):
            path=root/f'{j}-{i}.json'
            if not path.exists():
                body=dict(model=model,messages=[dict(role='user',content=prompt)],
                          temperature=0,max_tokens=1500)
                req=urllib.request.Request(base+'/chat/completions',json.dumps(body).encode(),headers)
                with client.open(req,timeout=180) as response:
                    raw=json.load(response)
                text=raw['choices'][0]['message']['content']
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(raw))
                tmp.replace(path)
            text=json.loads(path.read_text())['choices'][0]['message']['content']
            try:
                errors=grade(parse_response(text),gold,prior)
            except (ValueError,TypeError):
                errors=['invalid JSON']
            results.setdefault(name+' '+kind,{})[mode]=int(not errors)
            print(model,name,kind,mode,errors)
        f,r=[sum(pair[m] for pair in results.values()) for m in ('fresh','revision')]
        counts={k:0 for k in ('both','fresh_only','revision_only','neither')}
        for pair in results.values():
            i=2*pair['fresh']+pair['revision']
            counts[['neither','revision_only','fresh_only','both'][i]]+=1
        print(model,counts)
        print(model,'fresh',f,'revision',r,'of 15 each. Gap (pp)',100*(f-r)/15)
        (root/f'summary-{j}.json').write_text(json.dumps(results,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--models',nargs=2,required=True)
    p.add_argument('--base',default='http://localhost:1234/v1')
    p.add_argument('--out',default='runs')
    run(p.parse_args())
