"""사활·수상전 완전탐색. 정한 구역(region) 안의 모든 수순을 펼친 뒤,
'공격 쪽이 강제로 따낼 수 있는 국면'을 끝에서부터 거꾸로 표시한다(최소 고정점).
무한 반복이나 빅은 '따낼 수 없음'이 된다. 패는 어느 쪽이 패를 이기는지 둘 다 풀어서 비교한다."""
from goban import *
import sys
from collections import deque
def solve(b,target,region,att='W',turn='W',ko='none',limit=400000):
    """target을 att가 강제로 따낼 수 있으면 True.
    ko: 'none'=규칙대로, 'att'/'def'=그쪽은 팻감이 무한(금지된 패를 바로 되따냄)."""
    return Solver(b,target,region,att,ko,limit).win(b,turn)
class Solver:
    def __init__(s,b,target,region,att='W',ko='none',limit=400000):
        s.b0=b; s.t=xy(target); s.R=[xy(q) for q in region.split()]; s.att=att; s.ko=ko; s.limit=limit
        s.dc=other(att); s.id={}; s.kids=[]; s.par=[]; s.turns=[]; s.val=[]; s.dist={}
        s.free={'att':att,'def':s.dc}.get(ko)
        s.rs=set(s.R)
    def key(s,b,c):
        k=b.ko if b.ko and s.free!=c else None
        return (frozenset(b.g.items()),k,c)
    def add(s,b,c,todo):
        k=s.key(b,c)
        if k in s.id: return s.id[k]
        i=len(s.kids); s.id[k]=i; s.kids.append(None); s.par.append([]); s.turns.append(c)
        w=s.t not in b.g or b.g[s.t]!=s.dc
        s.val.append(w)
        if not w: todo.append((i,b,c))
        assert i<s.limit,"국면이 너무 많음"
        return i
    def expand(s,b,c):
        todo=[]; root=s.add(b,c,todo); new=[]
        while todo:
            i,b,c=todo.pop(); ks=[]
            for m in s.R+[None]:
                d=b.copy()
                if s.free==c: d.ko=None
                if m is None: d.ko=None
                else:
                    if m in d.g: continue
                    try: d.play(c,m)
                    except Illegal: continue
                ks.append(s.add(d,other(c),todo))
            s.kids[i]=ks; new.append(i)
            for k in ks: s.par[k].append(i)
        # 거꾸로 표시
        cnt=getattr(s,'cnt',{}); s.cnt=cnt
        for i in new: cnt[i]=len(s.kids[i])
        q=[i for i,v in enumerate(s.val) if v]; done=getattr(s,'done',set()); s.done=done
        q=[i for i in q if i not in done or any(p in set(new) for p in s.par[i])] if done else q
        q=deque(q)
        for i in q: s.dist.setdefault(i,0)
        while q:
            j=q.popleft()
            if j in done: continue
            done.add(j)
            for p in s.par[j]:
                if s.val[p]: continue
                if s.turns[p]==s.att: s.val[p]=True; s.dist[p]=s.dist[j]+1; q.append(p)
                else:
                    cnt[p]-=1
                    if cnt[p]==0: s.val[p]=True; s.dist[p]=s.dist[j]+1; q.append(p)
        return root
    def win(s,b,turn):
        k=s.key(b,turn)
        if k not in s.id:
            if s.id: # 뿌리에서 닿지 않은 국면은 새로 푼다
                return Solver(b,nm(s.t)," ".join(nm(r) for r in s.R),s.att,s.ko,s.limit).win(b,turn)
            s.expand(b,turn)
        return s.val[s.id[k]]
    def line(s,b,turn):
        """잡히는 국면에서: 공격은 가장 빠르게, 수비는 가장 오래 버티는 수순."""
        assert s.win(b,turn); r=[]; b=b.copy(); c=turn
        while s.t in b.g:
            best=None
            for m in s.R+[None]:
                d=b.copy()
                if s.free==c or m is None: d.ko=None
                if m:
                    try: d.play(c,m)
                    except Illegal: continue
                if not s.win(d,other(c)): continue
                v=s.dist[s.id[s.key(d,other(c))]]
                if best is None or (v<best[0] if c==s.att else v>best[0]): best=(v,m,d)
            r.append(nm(best[1]) if best[1] else 'pass'); b=best[2]; c=other(c)
        return r
    def good(s,b,turn):
        """turn이 목적을 이루는 첫 수 전부 (공격=따낸다, 수비=산다). 'pass' 포함."""
        r=[]
        for m in s.R+[None]:
            d=b.copy()
            if s.free==turn or m is None: d.ko=None
            if m:
                try: d.play(turn,m)
                except Illegal: continue
            if s.win(d,other(turn))==(turn==s.att): r.append(nm(m) if m else 'pass')
        return r
def status(b,target,region,att='W',**k):
    """{먼저 두는 쪽: (패를 공격이 이길 때 죽나, 패를 수비가 이길 때 죽나)}  (T,T)=죽음 (F,F)=삶 (T,F)=패"""
    r={}
    A=Solver(b,target,region,att,'att',**k); D=Solver(b,target,region,att,'def',**k)
    for t in('B','W'): r[t]={(True,True):'죽음',(False,False):'삶',(True,False):'패',(False,True):'?'}[(A.win(b,t),D.win(b,t))]
    return r
def goods(b,target,region,turn,att='W',**k):
    A=Solver(b,target,region,att,'att',**k); D=Solver(b,target,region,att,'def',**k)
    return A.good(b,turn),D.good(b,turn)
def enclose(eye,n=9,inner=None):
    """빈 곳 모양(eye)을 흑이 감싸고 그 바깥을 백이 감싼 판. (흑은 대각까지 이어 한 덩어리로)"""
    E={xy(q) for q in eye.split()}; b=Board(n=n)
    nb8=lambda S:{(x+i,y+j) for x,y in S for i in(-1,0,1) for j in(-1,0,1) if 0<=x+i<n and 0<=y+j<n}
    Bk=nb8(E)-E; W_={q for p in Bk for q in b.nb(p)}-Bk-E
    b.g={**{p:'B' for p in Bk},**{p:'W' for p in W_}}; return b
