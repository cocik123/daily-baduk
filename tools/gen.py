"""바둑 문제 만들기 → ../data.js
무작위로 모양을 만들고, 규칙 엔진과 완전탐색으로 풀어서, 답이 딱 하나인 것만 남긴다.
푸는 사람은 늘 흑이다. 실행: python gen.py  (씨앗을 고정해서 다시 돌려도 같은 문제가 나온다)"""
import random,json,hashlib,sys,os
from multiprocessing import Pool
from solver import *
sys.setrecursionlimit(9000)
N=9; I=lambda p:p[0]+N*p[1]; ALL=[(x,y) for x in range(N) for y in range(N)]
SYM=[lambda p:p,lambda p:(8-p[0],p[1]),lambda p:(p[0],8-p[1]),lambda p:(8-p[0],8-p[1]),lambda p:(p[1],p[0]),lambda p:(8-p[1],p[0]),lambda p:(p[1],8-p[0]),lambda p:(8-p[1],8-p[0])]
def mk(g):
    b=Board(); b.g=dict(g); return b
def okb(b): return all(b.libs(p) for p in b.g)
def swap(b): return mk({p:other(c) for p,c in b.g.items()})
def groups(b,c=None):
    seen=set(); r=[]
    for p in sorted(b.g):
        if p in seen or (c and b.g[p]!=c): continue
        g=b.group(p); seen|=g; r.append(g)
    return r
def tr(b,c,p):
    d=b.copy()
    try: x=d.play(c,p)
    except Illegal: return None,None
    return d,x
def canon(b,extra=()):
    return min(repr(sorted((f(p),c) for p,c in b.g.items()))+repr(sorted(map(f,extra))) for f in SYM)
# 글만 다듬은 물음. 번호(id)는 푼 기록의 열쇠라서 처음 글로 계산해 그대로 둔다
OLDQ={'‘가’~‘라’ 가운데 흑이 둘 수 없는 곳은?':'가·나·다·라 중 흑이 둘 수 없는 곳은?','축으로 △ 백을 잡으려면 ‘가’와 ‘나’ 중 어디로 몰까요?':'축으로 △ 백을 잡으려면 가와 나 중 어디로 몰까요?','흑이 ‘가’에 두어 백을 따냈어요. 백은 바로 되따낼 수 있을까요?':'흑이 가에 두어 백을 따냈어요. 백은 바로 되따낼 수 있을까요?'}
def prob(les,kind,b,q,why,mark=(),ans=None,cand=(),opts=None,lines=None,lv=0):
    k=canon(b,list(mark)+list(cand))+kind+OLDQ.get(q,q)
    r=dict(id="%d-%s"%(les,hashlib.md5(k.encode()).hexdigest()[:7]),l=les,k=kind,b=sorted(I(p) for p in b.g if b.g[p]=='B'),w=sorted(I(p) for p in b.g if b.g[p]=='W'),q=q,y=why,a=ans if kind=='pick' else I(ans),lv=lv)
    if mark: r['m']=sorted(map(I,mark))
    if cand: r['c']=[I(p) for p in cand]
    if opts: r['o']=opts
    if lines: r['s']=lines
    return r
def scatter(R,n,w,h,pw=.5):
    x0,y0=R.randint(0,N-w),R.randint(0,N-h); cs=[(x0+i,y0+j) for i in range(w) for j in range(h)]
    b=mk({p:('W' if R.random()<pw else 'B') for p in R.sample(cs,n)}); return b if okb(b) else None
def numopts(R,k,lo=1):
    s={k}
    while len(s)<4: s.add(max(lo,k+R.randint(-3,3)))
    s=sorted(s); return s,s.index(k)
# ---------- 2강 활로와 따냄
def g2a(R):
    b=scatter(R,R.randint(5,9),4,4)
    if not b: return
    g=R.choice(groups(b)); k=len(b.libs(min(g)))
    if not 2<=len(g)<=5 or not any(b.g.get(q)==other(b.g[p]) for p in g for q in b.nb(p)): return
    s,i=numopts(R,k); edge=any(p[0] in(0,8) or p[1] in(0,8) for p in g)
    return prob(2,'pick',b,"△ 돌의 활로는 몇 개일까요?",f"선으로 이어진 빈 점만 세면 {k}개예요. 대각선 자리는 선이 닿지 않아 활로가 아니고, 두 돌이 함께 닿는 점은 한 번만 세요."+(" 판의 끝에는 선이 더 없어서 활로가 줄어요." if edge else ""),g,i,opts=[f"{x}개" for x in s],lv=len(g))
def g2b(R):
    b=scatter(R,R.randint(8,13),5,4)
    if not b: return
    a=[g for g in groups(b,'W') if len(b.libs(min(g)))==1]
    if len(a)!=1 or len(a[0])<2 or any(len(b.libs(min(g)))==1 for g in groups(b,'B')): return
    p=next(iter(b.libs(min(a[0])))); d,x=tr(b,'B',p)
    if d is None: return
    return prob(2,'tap',b,"△ 백 돌을 따내세요.",f"백의 활로가 여기 하나만 남았어요. 이어진 돌은 활로를 함께 쓰기 때문에, 마지막 활로를 막으면 {len(x)}개가 한꺼번에 들려 나가요.",a[0],p,lines={str(I(p)):[I(p)]},lv=3+len(x))
# ---------- 3강 단수
def g3a(R):
    b=scatter(R,R.randint(5,9),5,4,.6)
    if not b: return
    a=[g for g in groups(b,'B') if len(b.libs(min(g)))==1]
    if len(a)!=1 or any(len(b.libs(min(g)))==1 and len(g)>1 for g in groups(b,'W')): return
    t=min(a[0]); ok=[]
    for m in ALL:
        if m in b.g: continue
        d,x=tr(b,'B',m)
        if d and len(d.libs(t))>=2 and not can_capture(d,t,'W'): ok.append((m,x,len(d.libs(t))))
    if len(ok)!=1 or ok[0][2]<3: return
    m,x,k=ok[0]; ext=next(iter(b.libs(t)))
    if x: 
        if m==ext: return
        w="달아나는 대신 나를 몰던 백을 따내는 수예요. 몰던 돌이 사라진 자리가 그대로 활로가 돼요."
    else: w="막히기 직전의 마지막 활로로 늘었어요."
    return prob(3,'tap',b,"△ 흑이 단수예요. 살려 보세요.",w+f" 활로가 1개에서 {k}개로 늘어요.",a[0],m,lines={str(I(m)):[I(m)]},lv=5+3*bool(x))
def g3b(R):
    b=scatter(R,R.randint(6,9),5,4)
    if not b or any(len(b.libs(p))<2 for p in b.g): return
    ok=[]
    for m in ALL:
        if m in b.g: continue
        d,x=tr(b,'B',m)
        if d is None: continue
        a=[g for g in groups(d,'W') if len(d.libs(min(g)))==1]
        if len(a)>=2 and len(set().union(*[d.libs(min(g)) for g in a]))>=2: ok.append((m,d,a))
    if len(ok)!=1 or len(ok[0][1].libs(ok[0][0]))<2: return
    m,d,a=ok[0]
    return prob(3,'tap',b,"한 수로 두 곳을 동시에 단수로 만드세요(양단수).","백의 두 덩어리가 함께 쓰던 활로예요. 한 수로 양쪽 활로가 다 줄어 둘 다 단수가 돼요. 백은 한 번에 한 수만 둘 수 있어서 보통 한쪽밖에 못 살려요.",(),m,lines={str(I(m)):[I(m)]},lv=9)
# ---------- 4강 착수금지
def g4(R):
    b=scatter(R,R.randint(11,16),5,5,.68)
    if not b: return
    bad=[];tricky=[];free=[]
    for m in ALL:
        if m in b.g: continue
        d,x=tr(b,'B',m); sur=all(q in b.g for q in b.nb(m))
        if d is None: bad.append(m)
        elif x and all(b.g.get(q)=='W' for q in b.nb(m)): tricky.append((m,len(x)))
        elif any(q in b.g for q in b.nb(m)): free.append(m)
    if len(bad)!=1 or not tricky or len(free)<2: return
    c=[bad[0],tricky[0][0]]+R.sample(free,2); R.shuffle(c)
    return prob(4,'tap',b,"‘가’~‘라’ 가운데 흑이 둘 수 없는 곳은?",f"여기에 두면 내 돌의 활로가 0이고, 따낼 백 돌도 없어요. 똑같이 막혀 보이는 ‘{'가나다라'[c.index(tricky[0][0])]}’는 두는 순간 백 {tricky[0][1]}개가 따여 활로가 생기니 둘 수 있어요. 상대 돌을 먼저 들어낸 뒤 내 활로를 세기 때문이에요.",(),bad[0],c,lv=len(b.g))
# ---------- 5강 연결과 끊음
def g5(R):
    b=scatter(R,R.randint(6,10),5,4)
    if not b or any(len(b.libs(p))<2 for p in b.g): return
    cut=R.random()<.5; c='W' if cut else 'B'; G=[g for g in groups(b,c) if len(g)>=2]
    if len(G)!=2: return
    com=b.libs(min(G[0]))&b.libs(min(G[1]))
    if len(com)!=1: return
    m=next(iter(com)); d,x=tr(b,c,m)
    if d is None or len(d.libs(m))<3: return
    e,x=tr(b,other(c),m)
    if e is None or x or len(e.libs(m))<2 or sum(b.g.get(q)==other(c) for q in b.nb(m))<1: return
    if cut: return prob(5,'tap',b,"△ 백 두 덩어리를 끊으세요.","두 덩어리에 함께 붙은 빈 점은 여기 하나예요. 백이 두면 이어져 활로를 함께 쓰고, 흑이 두면 각자 살길을 찾아야 해요. 돌볼 곳이 둘로 늘기 때문에 끊긴 쪽이 바빠져요.",G[0]|G[1],m,lines={str(I(m)):[I(m)]},lv=len(b.g))
    return prob(5,'tap',b,"△ 흑 두 덩어리를 한 수로 이으세요.",f"두 덩어리에 함께 붙은 빈 점은 여기 하나예요. 이으면 한 덩어리가 되어 활로 {len(d.libs(m))}개를 함께 써요. 백이 먼저 두면 끊겨요.",G[0]|G[1],m,lines={str(I(m)):[I(m)]},lv=len(b.g))
# ---------- 6강 축
def ladder(b,t,m):
    b=b.copy(); r=[]; c='B'
    while True:
        if c=='B':
            if len(b.libs(t))==1: m=next(iter(b.libs(t)))
            elif r: m=next(q for q in sorted(b.libs(t)) if (lambda d:d[0] and can_capture(d[0],t,'B',False))(tr(b,'B',q)))
            b.play('B',m); r.append(I(m))
            if t not in b.g: return r
        else:
            m=next(iter(b.libs(t))); d,_=tr(b,'W',m)
            if d is None: r.append(-1); c='B'; continue
            b=d; r.append(I(m))
        c=other(c)
def g6(R):
    t=(R.randint(1,7),R.randint(1,7)); b=mk({t:'W'}); nb=b.nb(t)
    for q in R.sample(nb,2): b.g[q]='B'
    for q in R.sample([p for p in ALL if p not in b.g],R.randint(1,4)): b.g[q]=R.choice('BBW')
    if any(len(b.libs(p))<2 for p in b.g): return
    L2=sorted(b.libs(t))
    if len(b.group(t))>1 or len(L2)!=2: return
    res=[(lambda d:bool(d) and len(d.libs(q))>=2 and can_capture(d,t,'B',False))(tr(b,'B',q)[0]) for q in L2]
    if sum(res)==1:
        m=L2[res.index(True)]; ln=ladder(b,t,m)
        if len(ln)<7: return
        return prob(6,'tap',b,"축으로 △ 백을 잡으려면 ‘가’와 ‘나’ 중 어디로 몰까요?",f"이쪽에서 몰면 백이 늘어도 활로가 늘 2개에서 1개로 돌아와요. 판의 끝이나 흑 돌에 막힐 때까지 {len(ln)}수 만에 잡혀요. 반대쪽에서 몰면 백이 활로를 3개로 늘리거나 백 돌과 이어져 빠져나가요.",[t],m,L2,lines={str(I(m)):ln},lv=len(ln))
def g6b(R):
    f=R.choice(SYM); b=Board("B7 C8 D8","C7"); p=R.choice([q for q in ALL if q not in b.g and q[0]+q[1]>2])
    b.g[p]='W'; b=mk({f(q):c for q,c in b.g.items()}); t=f(xy("C7"))
    if len(b.libs(t))!=2 or len(b.group(t))>1: return
    r=can_capture(b,t,'B'); one=f(p)
    return prob(6,'pick',b,"흑이 먼저예요. △ 백을 축으로 잡을 수 있을까요?",("멀리 있는 백 돌이 축이 지나가는 길에 닿지 않아요. 그래서 끝까지 몰면 잡혀요." if r else "다른 백 돌이 축이 지나가는 길목에 있어요(축머리). 달아나던 백이 그 돌에 닿는 순간 활로가 늘어, 몰던 흑에 끊는 자리만 남아요."),[t],0 if r else 1,opts=["잡을 수 있다","못 잡는다"],lv=20)
# ---------- 9강 패
def g9(R):
    b=scatter(R,R.randint(9,13),5,4)
    if not b: return
    c=[]
    for m in ALL:
        if m in b.g: continue
        d,x=tr(b,'B',m)
        if d and x and len(d.libs(m))==1 and len(d.group(m))==1: c.append((m,d,x))
    if len(c)!=1: return
    m,d,x=c[0]; q=next(iter(d.libs(m)))
    if len(x)==1: return prob(9,'pick',b,"흑이 ‘가’에 두어 백을 따냈어요. 백은 바로 되따낼 수 있을까요?","한 점을 따낸 흑 돌이 다시 한 점으로 단수가 된 모양, 패(劫)예요. 바로 되따내면 똑같은 판이 끝없이 되풀이되기 때문에, 백은 다른 곳에 한 번 둔 다음에만 되따낼 수 있어요.",(),1,[m],["바로 되따낼 수 있다","한 번은 다른 곳에 둬야 한다"],lv=len(b.g))
    if not d.legal('W',q): return
    return prob(9,'pick',b,"흑이 ‘가’에 두어 백을 따냈어요. 백은 바로 되따낼 수 있을까요?",f"흑이 따낸 돌은 {len(x)}개예요. 백이 되따내도 처음과 다른 판이 되니 되풀이가 아니에요. 그래서 패가 아니고, 바로 되따낼 수 있어요.",(),0,[m],["바로 되따낼 수 있다","한 번은 다른 곳에 둬야 한다"],lv=len(b.g))
# ---------- 10강 계가
def g10(R):
    f=R.choice(SYM); x=R.randint(3,5); g={}
    for y in range(9):
        g[(x,y)]='B'; g[(x+1,y)]='W'; x=min(6,max(2,x+R.choice((-1,0,0,1))))
    b=mk({f(p):c for p,c in g.items()}); T=b.territory(); B_,W_=len(T['B']),len(T['W'])
    if T['N'] or not okb(b): return
    if R.random()<.5:
        s,i=numopts(R,B_); return prob(10,'pick',b,"다 둔 판이에요. 흑 집은 몇 집일까요?",f"흑 돌로 에워싼 빈 점이 {B_}개라 {B_}집이에요. 돌이 놓인 자리는 집이 아니에요. 한 줄씩 끊어서 세면 덜 틀려요.",(),i,opts=[f"{k}집" for k in s],lv=1)
    d=B_-W_; o=[f"흑이 {abs(d) or 2}집 이김",f"백이 {abs(d) or 2}집 이김","비김"]
    return prob(10,'pick',b,"다 둔 판이에요. 덤과 잡은 돌이 없다면 결과는?",f"흑 {B_}집, 백 {W_}집이에요. "+("집 수가 같아 비겨요." if d==0 else f"차이는 {abs(d)}집이에요."),(),0 if d>0 else 1 if d<0 else 2,opts=o,lv=2)
# ---------- 풀이 프로그램으로 만드는 사활
def try_(b,m,c):
    d,x=tr(b,c,m); return d
def cut(l): 
    r=[]
    for q in l:
        if q=='pass': break
        r.append(I(xy(q)))
    return r[:9]
def full(b,t,reg,att,lim=9000):
    """흑이 둘 차례. 답이 하나면 (답, 갈래별 수순, 답의 수순)"""
    rs=" ".join(map(nm,reg)); T=nm(t); A,D=Solver(b,T,rs,att,'att',lim),Solver(b,T,rs,att,'def',lim)
    A.win(b,'B'); D.win(b,'B')      # 뿌리에서 한 번만 펼치면 아래 질문은 모두 표에서 찾는다
    a=A.good(b,'B')
    if len(a)!=1 or a[0]=='pass' or D.good(b,'B')!=a: return
    m=xy(a[0]); S={}; kill=att=='B'
    for q in reg:
        d=try_(b,q,'B')
        if not d: continue
        if kill:
            if q==m: S[str(I(q))]=[I(q)]+cut(D.line(d,'W')); continue
            r=[z for z in D.good(d,'W')]; S[str(I(q))]=[I(q)]+([] if 'pass' in r else [I(xy(r[0]))])
        elif q==m:
            best=None
            for z in reg:
                e=try_(d,z,'W')
                if not e: continue
                g=A.good(e,'B')
                if 'pass' in g or not g: continue
                if best is None or len(g)<best[0]: best=(len(g),[I(m),I(z),I(xy(g[0]))])
            S[str(I(q))]=best[1] if best else [I(m)]
        else: S[str(I(q))]=[I(q)]+cut(A.line(d,'W'))
    return m,S
def tag(b,t,m):
    """잡는 수 m이 어떤 맥인지: 7 환격, 19 촉촉수, 20 먹여치기 후보, 0 그 밖"""
    d,x=tr(b,'B',m)
    if x: return 0
    L_=d.libs(m)
    if len(L_)==1:
        p=next(iter(L_)); e,x2=tr(d,'W',p)
        if e and m in x2:
            f,x3=tr(e,'B',m)
            if f and t in x3 and len(x3)>=2 and len(x2)==1: return 7
            return 20 if len(x2)==1 else 0
    if len(d.libs(t))==1:
        e,_=tr(d,'W',next(iter(d.libs(t))))
        if e and t in e.g and len(e.libs(t))==1 and len(e.group(t))>len(d.group(t)): return 19
    return 0
def why_(b,t,reg,att,m,line):
    """(강, 설명, 보여줄 수순). 수순에서 실제로 일어나는 일만 말한다."""
    rs=" ".join(map(nm,reg)); T=nm(t)
    if att=='B':
        k=tag(b,t,m)
        if k:
            d,_=tr(b,'B',m); p=next(iter(d.libs(m) if k!=19 else d.libs(t))); e,_=tr(d,'W',p)
            if k==19:
                q=next(iter(e.libs(t))); f,x=tr(e,'B',q)
                if f: return 19,f"촉촉수(몰아떨구기)예요. 단수를 치면 백이 이어야 하는데, 이어도 활로가 다시 하나뿐이라 {len(x)}개가 통째로 잡혀요. 덩어리는 커졌는데 활로는 늘지 않았기 때문이에요.",[I(m),I(p),I(q)]
            elif k==7:
                f,x=tr(e,'B',m); return 7,f"일부러 잡히는 자리에 두는 환격이에요. 백이 따내면 백의 활로가 하나로 줄어요. 흑이 같은 자리에 다시 두어 {len(x)}개를 잡아요.",[I(m),I(p),I(m)]
            else:
                g=[q for q in Solver(e,T,rs,'B','def').good(e,'B') if q!='pass']
                f,x=tr(e,'B',m)          # 같은 자리에 되두어 여러 개를 잡으면 환격
                if g and f and len(x)>=2 and nm(m) in g: return 7,f"환격이에요. 한 점을 내주면 백이 따낸 돌의 활로가 하나뿐이에요. 흑이 같은 자리에 다시 두어 백 {len(x)}개를 잡고, 그 바람에 △ 백도 살 수 없게 돼요.",[I(m),I(p),I(m)]
                if g: return 20,"먹여치기예요. 한 점을 일부러 먹이면, 백은 따내면서 자기 활로나 집이 될 자리를 스스로 메우게 돼요. 한 점을 주고 백의 숨통을 줄이는 거래예요.",[I(m),I(p),I(xy(g[0]))]
        e=try_(b,m,'W')
        if e and not solve(e,T,rs,'B','B'): return 0,"급소예요. 백이 먼저 여기에 두면 살아요. 상대에게 가장 좋은 자리를 먼저 차지하는 것이 잡는 수예요.",line
        return 0,"백이 살려고 둘 수 있는 자리를 모두 따져 봐도 잡혀요. 흑이 다른 곳에 먼저 두면 백이 버텨요.",line
    e=try_(b,m,'W')
    if e and solve(e,T,rs,'W','B'): return 0,"급소예요. 백이 먼저 여기에 두면 흑은 죽어요. 양쪽 모두에게 가장 급한 자리라서 한 수 차이로 삶과 죽음이 갈려요.",line
    return 0,"백이 어디로 들어와도 버틸 수 있는 자리는 여기뿐이에요. 다른 곳에 두면 백에게 잡혀요.",line
def nb8(S): return {(x+i,y+j) for x,y in S for i in(-1,0,1) for j in(-1,0,1) if 0<=x+i<N and 0<=y+j<N}
def box(z):
    """find.mjs가 찾은 후보를 solver.py로 처음부터 다시 푼다. 두 프로그램의 답이 다르면 멈춘다."""
    w,x0,kill=z['w'],z['x0'],z['kill']; reg=[(x0+i%w,i//w) for i in range(w*z['h'])]; att,de=('B','W') if kill else ('W','B')
    g={p:att for p in nb8(reg)-set(reg)}; g.update({p:(att if z['A']>>i&1 else de) for i,p in enumerate(reg) if (z['A']|z['D'])>>i&1})
    b=mk(g); t=reg[z['t']]; T=b.group(t); em=[p for p in reg if p not in b.g]
    try: r=full(b,t,reg,att,20000)
    except AssertionError: return []
    assert r and r[0]==reg[z['ans']],("두 풀이가 다름",z,r)
    m,S=r; ln=S[str(I(m))]
    les,y,ln=why_(b,t,reg,att,m,ln); S[str(I(m))]=ln
    if len(ln)<3: return []
    f=random.Random(z['A']*65536+z['D']).choice(SYM); lv=len(em)+len(ln)
    if les==0: les=13 if lv<=9 else 15
    F=lambda i:-1 if i<0 else I(f((i%N,i//N)))
    return [prob(les,'tap',mk({f(p):c for p,c in b.g.items()}),"흑 차례예요. △ 백을 잡으세요." if kill else "흑 차례예요. △ 흑을 살리세요.",y,[f(p) for p in T],f(m),lines={str(F(int(k))):[F(i) for i in v] for k,v in S.items()},lv=lv)]
# ---------- 7강 장문: 가두는 그물
def loose(b,t,c,n):
    """흑이 t를 앞으로 n수 안에 잡는가. 활로 3개까지 쫓아간다."""
    if t not in b.g: return True
    L_=b.libs(t)
    if n==0 or len(L_)>3: return False
    if c=='B':
        if len(L_)==1: return b.legal('B',next(iter(L_)))
        ms=L_|({r for q in L_ for r in b.nb(q) if r not in b.g} if n>2 else set())
        return any(d and loose(d,t,'W',n-1) for d in(tr(b,'B',q)[0] for q in ms))
    ms=set(L_)
    for p in b.group(t):
        for q in b.nb(p):
            if b.g.get(q)=='B' and len(b.libs(q))==1: ms|=b.libs(q)
    return all(loose(d,t,'B',n-1) for d in(tr(b,'W',q)[0] for q in ms) if d)
def net(R):
    t=(R.randint(2,6),R.randint(2,6)); b=mk({t:'W'}); c=b.nb(t)
    for q in R.sample(c,2): b.g[q]='B'
    for q in R.sample(sorted(nb8(nb8([t]))-set(b.g)),R.randint(1,3)): b.g[q]='B'
    for q in R.sample([p for p in ALL if p not in nb8(nb8([t]))],R.randint(1,2)): b.g[q]='W'   # 축머리: 축으로는 못 잡게
    if any(len(b.libs(p))<2 for p in b.g): return
    G=[b.group(t)]
    if len(G[0])>1: return
    L_=b.libs(t)
    if len(L_)!=2 or not all(2<=q[0]<=6 and 2<=q[1]<=6 for q in G[0]): return
    for q in L_:                       # 단수로 모는 수(축)로는 못 잡아야 장문 문제가 된다
        d,_=tr(b,'B',q)
        if d and can_capture(d,t,'B',False): return
    ok=[]
    for m in ALL:
        if m in b.g or m in L_: continue
        d,_=tr(b,'B',m)
        if d and can_capture(d,t,'B',False): ok.append((m,d))
    if len(ok)!=1: return
    m,d=ok[0]; near=nb8(nb8([t])); wide=sorted(near-set(d.g))
    # 백의 첫 응수를 활로가 아닌 자리까지 모두 넣어서 다시 확인한다
    for q in wide:
        e,_=tr(d,'W',q)
        if e and not can_capture(e,t,'B',True,40,wide): return
    # 활로 3개까지 허용하는 더 넓은 탐색으로도 다른 자리에서는 안 잡혀야 답이 하나다
    for q in sorted(near-set(b.g)-{m}):
        c,_=tr(b,'B',q)
        if c and loose(c,t,'W',4): return
    e=d; ln=[I(m)]
    q=max(L_,key=lambda q:len(tr(e,'W',q)[0].libs(t)) if tr(e,'W',q)[0] else -1); e,_=tr(e,'W',q)
    if e and len(e.libs(t))<=2:
        ln.append(I(q))
        for z in sorted(e.libs(t)):
            h,_=tr(e,'B',z)
            if h and (t not in h.g or can_capture(h,t,'B',False)): ln.append(I(z)); break
    return prob(7,'tap',b,"단수로 몰면 달아나요. △ 백을 가두는 한 수는?","장문이에요. 붙여서 모는 대신 한 칸 떨어져 나갈 길 앞을 막아요. 백이 어느 쪽으로 늘어도 활로가 둘을 넘지 못해 다시 막혀요. 쫓지 않고 그물을 치는 수예요.",G[0],m,lines={str(I(m)):ln},lv=10+len(b.g))
# ---------- 8·11·12·14강 궁도(에워싼 빈 곳)
def shapes(n):
    S={frozenset([(0,0)])}
    for _ in range(n-1):
        S={s|{q} for s in S for p in s for q in((p[0]+1,p[1]),(p[0]-1,p[1]),(p[0],p[1]+1),(p[0],p[1]-1)) if q not in s}
        S={frozenset((x-min(a for a,_ in s),y-min(b for _,b in s)) for x,y in s) for s in S}
    return sorted(map(sorted,S))
def sname(v):
    n=len(v); d=sorted(sum((x+i,y+j) in v for i,j in((1,0),(-1,0),(0,1),(0,-1))) for x,y in v); st=len({x for x,y in v})==1 or len({y for x,y in v})==1
    if n==3: return "직삼궁" if st else "곡삼궁"
    if n==4: return "직사궁" if st else "정사궁" if d==[2]*4 else "꽃사궁" if d[-1]==3 else "곡사궁" if max(len({x for x,y in v}),len({y for x,y in v}))==3 and any(all((x+k*i,y+k*j) in v for k in(0,1,2)) for x,y in v for i,j in((1,0),(0,1))) else "번개사궁"
    if n==5 and d[-1]==4: return "오궁도화"
    if n==5 and d==[1,2,2,2,3]: return "방오궁"
    if n==6 and d==[1,1,2,2,2,4]: return "매화육궁"
    return f"빈 곳 {n}칸"
def eyes(a):
    v,pos,seed=a; R=random.Random(seed); xs=max(x for x,y in v); ys=max(y for x,y in v)
    ox,oy={'c':(4-xs//2-(xs>5),4-ys//2),'s':(4-xs//2,0),'k':(0,0)}[pos]; e=[(x+ox,y+oy) for x,y in v]; n=len(v)
    if any(not(0<=x<9 and 0<=y<9) for x,y in nb8(e)) or (pos=='c' and (min(x for x,y in e)<2 or max(x for x,y in e)>6 or min(y for x,y in e)<2 or max(y for x,y in e)>6)): return []
    b=enclose(" ".join(map(nm,e))); t=min(p for p in b.g if b.g[p]=='B')
    if len(b.group(t))!=sum(c=='B' for c in b.g.values()): return []
    f=R.choice(SYM); r=[]; name=sname(set(v)); les=14 if pos=='k' else 8 if n==3 else 11 if n==4 else 12
    try: s=status(b,nm(t)," ".join(map(nm,e)))
    except AssertionError: return []
    key=(s['W'],s['B']); fb=lambda b:mk({f(p):c for p,c in b.g.items()}); F=lambda i:I(f((i%N,i//N)))
    O=["이대로 살아 있다","먼저 두는 쪽이 정한다","이대로 죽어 있다"]; T={('삶','삶'):0,('죽음','삶'):1,('죽음','죽음'):2}
    W=[f"{name}{'이에요' if (ord(name[-1])-0xAC00)%28 else '예요'}.","" ]
    if key in T:
        k=T[key]; y=[" 백이 먼저 급소를 찔러도 흑이 남은 자리를 받아 두 집이 나요. 그래서 지금은 손을 빼도 돼요."," 급소가 하나예요. 흑이 먼저 두면 살고, 백이 먼저 두면 죽어요. 그래서 바로 두어야 하는 급한 자리예요."," 흑이 먼저 둬도 백이 남은 급소를 차지해 두 집이 안 나요. 여기에 더 두면 돌만 늘어나니 손해예요."][k]
        r.append(prob(les,'pick',fb(b),"흑의 안쪽이 비어 있어요. 이 흑은 어떤 상태일까요?",W[0]+y,(),k,opts=O,lv=n*2+1))
    elif key==('패','삶') and pos=='k':
        r.append(prob(14,'pick',fb(b),"귀의 흑이에요. 백이 먼저 두면 어떻게 될까요?",W[0]+" 귀에서는 돌의 활로가 원래 적어요. 백이 급소에 두면 서로 한 점을 따내는 패가 나고, 패를 이기는 쪽이 원하는 결과를 얻어요. 변이나 중앙의 같은 모양과 답이 달라지는 이유예요.",(),2,opts=["흑이 산다","흑이 죽는다","패가 된다"],lv=n*2+2))
    if key==('죽음','삶'):
        for kill in(0,1):
            c=swap(b) if kill else b; z=full(c,t,e,'B' if kill else 'W',60000)
            if not z: continue
            m,S=z; y=(" 여기를 차지하면 백의 안쪽이 두 집으로 나뉘지 않아요. 백이 먼저 두면 살아요." if kill else " 여기에 두면 안쪽이 나뉘어 두 집이 나요. 백이 먼저 두면 한 집밖에 안 나서 죽어요.")
            r.append(prob(les,'tap',fb(c),"흑 차례예요. 백의 급소는?" if kill else "흑 차례예요. 살려면 어디에 둘까요?",W[0]+y,(),f(m),lines={str(F(int(k))):[F(i) for i in q] for k,q in S.items()},lv=n*2+kill))
    return r
# ---------- 16~18강 수상전과 빅
def races():
    out=[]; REG="D1 D2 D3 G1 G2 G3"
    def A3(wl,bl): return B_("C1 C2 C3 C4 D4 E4 F1 F2 F3 "+" ".join("D%d"%i for i in range(3,wl,-1)),"E1 E2 E3 F4 G4 H4 H3 H2 H1 "+" ".join("G%d"%i for i in range(3,bl,-1)))
    B_=lambda b,w:Board(b,w)
    def res(b,bt,wt,r,turn): 
        w,l=solve(b,wt,r,'B',turn),solve(b,bt,r,'W',turn); assert not(w and l); return 0 if w else 1 if l else 2
    R=random.Random(5); opt=["흑이 백을 잡는다","백이 흑을 잡는다","서로 못 잡는다(빅)"]
    def add(les,b,bt,wt,r,why,lv):
        for turn in 'BW':
            k=res(b,bt,wt,r,turn); f=R.choice(SYM); c=mk({f(p):q for p,q in b.g.items()})
            out.append(prob(les,'pick',c,f"△끼리의 수싸움이에요. {'흑' if turn=='B' else '백'}이 먼저 두면?",why(k,turn),[f(p) for p in b.group(xy(bt))|b.group(xy(wt))],k,opts=opt,lv=lv+(turn=='W')))
    for w in(1,2,3):
        for l in(1,2,3):
            if (w,l)==(1,1): continue
            b=A3(w,l); assert (b.nlib("E1"),b.nlib("F1"))==(w,l)
            add(16,b,"F1","E1",REG,lambda k,t,w=w,l=l:f"흑의 활로 {l}개, 백의 활로 {w}개예요. 서로 한 수에 하나씩 줄이므로 활로가 많은 쪽이 이기고, 같으면 먼저 두는 쪽이 이겨요. "+("먼저 두는 이득은 딱 한 수라서, 활로 차이를 뒤집지 못해요." if w!=l else "여기서는 활로 수가 같아서 먼저 둔 쪽이 한 발 빨라요."),w+l)
    Y=Board("F1 F2 F3 G2 H2 H1 C1 C2 C3 D4 E4","D1 D2 D3 E3 F4 G3 H3 J2 J1"); M="흑만 집(G1 자리)이 있고, 가운데에 함께 쓰는 활로가 있어요. 백은 흑의 집을 마지막에 메워야 하는데, 그러려면 가운데를 먼저 메워 스스로 단수가 돼요. 그래서 집 있는 쪽이 유리해요(유가무가)."
    M=M.replace("(G1 자리)","")
    add(17,Y,"F1","D1","E1 E2 G1",lambda k,t:M,1)
    NN=Board("F1 F2 F3 G2 H2 H1 B1 B2 B3 C3 D4 E4","D1 D2 D3 E1 E2 E3 F4 G3 H3 J2 J1"); add(17,NN,"F1","D1","G1 C1 C2",lambda k,t:"흑에게 집이 있지만 가운데에 함께 쓰는 활로가 없어요. 백은 메울 수 있는 곳부터 차례로 메우면 되니, 이때는 집의 힘이 없고 활로 수만 겨뤄요. 흑의 활로는 1개, 백은 2개예요.",3)
    EE=Board("F1 F2 F3 G2 H2 H1 B1 B2 B3 C4 D4 E4","D1 D2 D3 E3 F4 G3 H3 J2 J1"); add(17,EE,"F1","D1","E1 E2 G1 C1 C2 C3",lambda k,t:"흑에게 집이 있어도 백의 바깥 활로가 3개나 돼요. 집 있는 쪽이 유리하다는 말은 바깥 활로가 비슷할 때 이야기예요. 활로가 많이 모자라면 한 수 차이로 결과가 갈려요.",5)
    K=Board("C1 C2 C3 C4 D4 E4 F1 F2 F3","D1 D2 D3 E3 F4 G4 G3 G2 G1"); add(18,K,"F1","D1","E1 E2",lambda k,t:"남은 활로 두 개를 흑과 백이 함께 써요. 먼저 메우는 쪽이 스스로 단수가 되어 잡혀요. 그래서 아무도 두지 않고 둘 다 살아요. 이것이 빅이에요.",1)
    MM=Board("F1 F2 G2 H2 H1 A1 A2 B3 C3 D3 E3","B1 B2 C2 D2 D1 E2 F3 G3 H3 J2 J1"); add(18,MM,"F1","D1","C1 E1 G1",lambda k,t:"양쪽에 집이 하나씩 있고, 가운데 활로 하나를 함께 써요. 그 하나를 메우는 쪽이 단수가 되어 먼저 잡혀요. 그래서 둘 다 못 두고 빅이 돼요.",3)
    X=Board("F1 F2 F3 D4 E4 C4 B1 B2 B3 C3 C2","D1 D2 D3 E3 F4 G4 G3 G1 G2 H1"); add(18,X,"F1","D1","E1 E2 C1",lambda k,t:"가운데 활로 두 개는 함께 쓰고, 백에게만 바깥 활로가 하나 더 있어요. "+("흑이 먼저 그 바깥 활로를 메우면 조건이 같아져 빅이 돼요." if k==2 else "백이 먼저면 그 한 수 여유로 가운데를 메워 흑을 잡아요."),5)
    S=Board("F1 F2 F3 D4 E4 C4 B1 B2 B3 B4 C3","D1 D2 D3 E2 E3 F4 G4 G3 H1 H2 H3"); r="E1 C1 C2 G1 G2"; add(16,S,"F1","D1",r,lambda k,t:"활로 수가 서로 같아서 먼저 두는 쪽이 이겨요. 단, 바깥 활로부터 메워야 해요. 함께 쓰는 가운데를 먼저 메우면 내 활로도 같이 줄거든요.",7)
    return out
# ---------- 실행
FAST={g2a:(12,1),g2b:(8,2),g3a:(12,3),g3b:(7,4),g4:(10,5),g5:(12,6),g6:(8,7),g6b:(6,8),g9:(9,9),g10:(10,10)}
def fast(a):
    i,n,seed=a; fn=list(FAST)[i]; R=random.Random(seed); out={}; tries=0
    two=fn in(g6b,g9); cnt=[0]*5
    while (min(cnt[:2])<n if two else len(out)<n*2) and tries<150000:
        tries+=1; p=fn(R)
        if p and p['id'] not in out and not(two and cnt[p['a']]>=n): out[p['id']]=p; cnt[p['a'] if two else 4]+=1
    L_=list(out.values())
    if L_ and L_[0]['k']=='pick' and fn in(g6b,g9):    # 답이 한쪽으로 몰리면 찍어도 맞으니 반반으로 맞춘다
        z=[[p for p in L_ if p['a']==k] for k in(0,1)]; L_=[p for q in zip(*z) for p in q]
    return L_[:n]
def slow(a):
    fn,seed,n=a; R=random.Random(seed); out=[]
    for _ in range(n):
        p=net(R)
        if p: out.append(p)
    return out
def cands(cache):
    """find.mjs 결과(c1.json…)에서 맥 문제는 모두, 나머지는 일부만 고른다"""
    import glob
    r=[z for q in sorted(glob.glob(os.path.join(cache,"c[0-9]*.json"))) for z in json.load(open(q))]; random.Random(2).shuffle(r); hit=[];rest=[]
    for z in r:
        reg=[(z['x0']+i%z['w'],i//z['w']) for i in range(z['w']*z['h'])]; k=0
        if z['kill']:
            b=mk({**{p:'B' for p in nb8(reg)-set(reg)},**{p:('B' if z['A']>>i&1 else 'W') for i,p in enumerate(reg) if (z['A']|z['D'])>>i&1}}); k=tag(b,reg[z['t']],reg[z['ans']])
        (hit if k else rest).append(z)
    seen=set(); u=[]
    for z in hit:                     # 같은 모양은 한 번만 푼다
        k=(z['w'],z['h'],z['x0'],z['A'],z['D'])
        if k not in seen: seen.add(k); u.append(z)
    return u[:300]+rest[:200]
STAGE={ # 이름: (함수, 일감). 서로 독립이라 동시에 돌려도 된다
 'fast':(fast,lambda:[(i,*FAST[f]) for i,f in enumerate(FAST)]),
 'eyes':(eyes,lambda:[(v,pos,i) for i,(v,pos) in enumerate((v,pos) for n in(3,4,5,6) for v in shapes(n) for pos in 'csk') if len(v)<6 or i%5==0]),
 'box':(box,lambda:cands(cache)),
 'net':(slow,lambda:[('net',5000+i,int(400*MULT)) for i in range(100)])}
if __name__=='__main__':
    # python gen.py <단계> <캐시 폴더> [배수] → 단계 결과 저장,  python gen.py merge <캐시 폴더> → ../data.js
    # box 단계 전에 find.mjs <씨앗> 25000 결과를 <캐시 폴더>/c<씨앗>.json으로 모아 둔다
    st,cache=sys.argv[1:3]; MULT=float(sys.argv[3]) if len(sys.argv)>3 else 1
    if st!='merge':
        f,jobs=STAGE[st]
        with Pool(int(os.environ.get('W','3'))) as pool: r=[p for x in pool.imap(f,jobs(),2) for p in x]
        json.dump(r,open(os.path.join(cache,st+".json"),"w",encoding="utf-8"),ensure_ascii=False); print(st,len(r)); sys.exit()
    P,ey,bx,nt=[json.load(open(os.path.join(cache,k+".json"),encoding="utf-8")) for k in('fast','eyes','box','net')]
    P+=races(); seen=set(); out=[]; CAP={8:12,11:16,12:16,14:14,13:16,15:16,7:14,19:12,20:12}
    from collections import defaultdict
    by=defaultdict(list); R=random.Random(1)
    def key(p): # 대칭이 같은 문제는 하나만
        b=mk({**{(i%9,i//9):'B' for i in p['b']},**{(i%9,i//9):'W' for i in p['w']}}); return canon(b)+p['k']+p['q']
    for p in P+ey+nt+bx:
        k=key(p)
        if k in seen: continue
        seen.add(k); by[p['l']].append(p)
    print('후보',{l:len(v) for l,v in sorted(by.items())})
    for l in sorted(by):
        v=by[l]
        if l in CAP and len(v)>CAP[l]:   # 문제 종류(질문)와 답이 고르게 섞이도록 뽑는다
            q=defaultdict(list); R.shuffle(v)
            for p in v: q[p['q']+(str(p['a']) if p['k']=='pick' else '')].append(p)
            v=[]; 
            while len(v)<CAP[l]:
                for z in q.values():
                    if z and len(v)<CAP[l]: v.append(z.pop())
        out+=sorted(v,key=lambda p:(p['lv'],p['id']))
    for p in out: del p['lv']
    assert len({p['id'] for p in out})==len(out)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data.js"),"w",encoding="utf-8",newline="\n").write("// tools/gen.py가 만든 파일. 직접 고치지 않는다. 자리 = 왼쪽부터 x + 9 × 아래부터 y\nconst Q=[\n"+",\n".join(json.dumps(p,ensure_ascii=False,separators=(",",":")) for p in out)+"\n];\n")
    from collections import Counter
    print(len(out),sorted(Counter(p['l'] for p in out).items()))
