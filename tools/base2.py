"""21~50강 문제의 공통 도구. add()가 자리·규칙·글을 검사하고 담는다."""
import random,hashlib,re,json
from goban import *
R=random.Random(2150); OUT=[]
def T_(s): return s.split() if isinstance(s,str) else list(s)
def P(q): return xy(q) if isinstance(q,str) else q
def I(p,n): p=P(p); return p[0]+n*p[1]
def sym(p,k,n):
    x,y=P(p)
    if k&1: x=n-1-x
    if k&2: y=n-1-y
    if k&4: x,y=y,x
    return x,y
DIR=re.compile('세로|가로|왼쪽|오른쪽|위쪽|아래쪽|위에서|아래에서|아래로|(?<!무작)위로|왼편|오른편|[A-T][0-9]')
def add(l,q,why,opts=None,a=0,B="",W="",n=9,v=None,c="",x=None,r="",f='b',m="",g=(),k=0,tap=None,h="",keep=False,lv=0):
    """opts: 첫째가 답(keep이면 a번째가 답이고 순서 유지). c: 후보 자리, 첫째가 답. tap: 직접 둘 자리.
    x: {자리:글자}, r: 답을 본 뒤 보여 줄 수순, f: 그 첫수 색, g: 칠할 자리, k: 판을 돌리는 방법"""
    s=lambda z:[sym(p,k,n) for p in T_(z)]
    b=Board(n=n)
    for col,z in(('B',B),('W',W)):
        for p in s(z): assert p not in b.g,(q,nm(p)); b.g[p]=col
    for p in b.g: assert b.libs(p),("활로 0",q,nm(p))
    assert not DIR.search(q+why+' '.join(opts or [])),("방향이나 좌표가 든 글",DIR.search(q+why+' '.join(opts or [])).group(),q)
    d=dict(l=l,k='pick',b=sorted(I(p,n) for p in b.g if b.g[p]=='B'),w=sorted(I(p,n) for p in b.g if b.g[p]=='W'),q=q,y=why)
    empty=not b.g and not c and not x and not g
    if n!=9: d['n']=n
    if empty: d['e']=1
    if v:
        p1,p2=(sym(p,k,n) for p in v); bx=[min(p1[0],p2[0]),min(p1[1],p2[1]),max(p1[0],p2[0]),max(p1[1],p2[1])]; d['v']=bx
        ins=lambda p:bx[0]<=p[0]<=bx[2] and bx[1]<=p[1]<=bx[3]
        for p in list(b.g)+s(c)+s([z for z in T_(r) if z!='pass'])+[sym(z,k,n) for z in (x or {})]: assert ins(p),("잘린 자리",q,nm(p))
    col='B' if f=='b' else 'W'
    if c:
        cs=s(c); ans=cs[0]
        for p in cs: assert b.legal(col,p),("둘 수 없는 후보",q,nm(p))
        assert len(set(cs))==len(cs); R.shuffle(cs); d['c']=[I(p,n) for p in cs]; d['o']=list('가나다라'[:len(cs)]); d['a']=cs.index(ans)
        if not r: r=[T_(c)[0]]
    elif tap: d['k']='tap'; d['a']=I(sym(tap,k,n),n); assert b.legal('B',sym(tap,k,n)); d['s']={str(d['a']):[I(p,n) for p in s(r or [tap])]}; r=""
    else:
        o=list(opts); t=o[a]
        if not keep: R.shuffle(o)
        assert len(set(o))==len(o),o; d['o']=o; d['a']=o.index(t)
    if r:
        t=b.copy(); cc=col
        for q_ in T_(r):
            if q_!='pass': t.play(cc,sym(q_,k,n))
            else: t.ko=None
            cc=other(cc)
        d['r']=[-1 if z=='pass' else I(sym(z,k,n),n) for z in T_(r)]
    if f!='b': d['f']='w'
    if x: d['x']=[[I(sym(p,k,n),n),str(t)] for p,t in x.items()]
    if m: d['m']=[I(p,n) for p in s(m)]
    if g: d['g']=sorted(I(p,n) for p in s(g))
    if h: d['h']=h
    d['id']="%d-%s"%(l,hashlib.md5(json.dumps([re.sub('‘([가나다라])’(?!년)',r'\1',q),d['b'],d['w'],d.get('c'),d.get('x'),d.get('v'),d.get('g'),d.get('m'),sorted(map(str,opts or []))],ensure_ascii=False).encode()).hexdigest()[:7])
    assert d['id'] not in {z['id'] for z in OUT},("겹치는 문제",q); d['lv']=lv; OUT.append(d); return d
def nums(k,R=R,step=1,lo=1):
    s={k}
    while len(s)<4: s.add(max(lo,k+step*R.randint(-3,3)))
    return sorted(s)
def numq(l,q,why,val,unit="집",step=1,**kw):
    s=nums(val,step=step); return add(l,q,why,[f"{z}{unit}" for z in s],s.index(val),keep=True,**kw)
def wall(R,n=9,lo=2,hi=7,blocks=(2,4)):
    """두 색이 한 덩어리씩인, 닫힌 경계. b[y]=그 줄에서 흑이 가진 폭"""
    while 1:
        w=[]; 
        while len(w)<n: w+=[R.randint(lo,hi)]*R.randint(*blocks)
        w=w[:n]
        if len(set(w))<2 or any(abs(w[i]-w[i+1])>2 for i in range(n-1)): continue
        g={}
        for y in range(n):
            z=[w[j] for j in(y-1,y,y+1) if 0<=j<n]
            for i in range(min(z)-1,w[y]): g[(i,y)]='B'
            for i in range(w[y],max(z)+1): g[(i,y)]='W'
        b=Board(n=n); b.g=g
        if solid(b): return b,w
def near(R):
    """덤이 승패를 가를 만큼 팽팽한 판"""
    while 1:
        b=wall(R)[0]; t=terr(b)
        if abs(t['B']-t['W']-6.5)<7: return b
def solid(b):
    """두 색이 저마다 한 덩어리(끊길 곳 없음)이고 주인 없는 자리가 없다"""
    if not all(any(c==k for c in b.g.values()) for k in 'BW'): return False
    if any(not b.libs(p) for p in b.g): return False
    for k in 'BW':
        s=[p for p in b.g if b.g[p]==k]
        if len(b.group(s[0]))!=len(s): return False
    return not b.territory()['N']
def terr(b): return {k:len(v) for k,v in b.territory().items()}
def st(b,c): return [p for p in b.g if b.g[p]==c]
def win(bs,ws,komi=6.5):
    d=bs-ws-komi; return f"{'흑' if d>0 else '백'} {half(abs(d))} 승",d
def half(d): return (f"{int(d)}집반" if d>=1 else "반집")
def winq(l,b,q,why,cap=(0,0),**kw):
    t=terr(b); bs,ws=t['B']+cap[0],t['W']+cap[1]; s,d=win(bs,ws); o={s}
    while len(o)<4: o.add(win(bs+R.choice([-9,-5,-3,-2,2,3,5,9]),ws)[0])
    return add(l,q,why.format(b=t['B'],w=t['W'],bs=bs,ws=ws,k=ws+6,r=s),sorted(o,key=lambda z:z!=s),0,B=st(b,'B'),W=st(b,'W'),**kw)
