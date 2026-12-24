"""바둑 규칙 엔진(활로·따냄·착수금지·패·계가). SundaySprint/baduk/goban.py에서 규칙 부분만 가져왔다."""
L="ABCDEFGHJKLMNOPQRST"
def xy(s): return L.index(s[0]), int(s[1:])-1
def nm(p): return L[p[0]]+str(p[1]+1)
class Illegal(Exception): pass
class Board:
    def __init__(s,B="",W="",n=9):
        s.n=n; s.g={}; s.ko=None; s.cap={'B':0,'W':0}
        for c,t in(('B',B),('W',W)):
            for q in t.split():
                assert xy(q) not in s.g,q; s.g[xy(q)]=c
        for p in s.g: assert s.libs(p),("활로 0인 돌",nm(p))
    def copy(s):
        b=Board(n=s.n); b.g=dict(s.g); b.ko=s.ko; b.cap=dict(s.cap); return b
    def nb(s,p):
        return [(p[0]+a,p[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=p[0]+a<s.n and 0<=p[1]+b<s.n]
    def group(s,p):
        c=s.g[p]; S={p}; st=[p]
        while st:
            for q in s.nb(st.pop()):
                if s.g.get(q)==c and q not in S: S.add(q); st.append(q)
        return S
    def libs(s,p): return {q for r in s.group(p) for q in s.nb(r) if q not in s.g}
    def play(s,c,p):
        """둔 뒤 따낸 돌 집합을 돌려준다. 규칙 위반이면 Illegal."""
        if isinstance(p,str): p=xy(p)
        if p in s.g: raise Illegal('occupied')
        if p==s.ko: raise Illegal('ko')
        s.g[p]=c; dead=set()
        for q in s.nb(p):
            if q in s.g and s.g[q]!=c and not s.libs(q): dead|=s.group(q)
        for q in dead: del s.g[q]
        if not s.libs(p):
            del s.g[p]; raise Illegal('suicide')
        s.cap[c]+=len(dead)
        s.ko=next(iter(dead)) if len(dead)==1 and len(s.group(p))==1 and len(s.libs(p))==1 else None
        return dead
    def legal(s,c,p):
        try: s.copy().play(c,p); return True
        except Illegal: return False
    def nlib(s,q): return len(s.libs(xy(q)))
    def territory(s):
        T={'B':set(),'W':set(),'N':set()}; seen=set()
        for x in range(s.n):
            for y in range(s.n):
                if (x,y) in s.g or (x,y) in seen: continue
                R={(x,y)}; st=[(x,y)]; cs=set()
                while st:
                    for q in s.nb(st.pop()):
                        if q in s.g: cs.add(s.g[q])
                        elif q not in R: R.add(q); st.append(q)
                seen|=R; T[cs.pop() if len(cs)==1 else 'N']|=R
        return T
def other(c): return 'W' if c=='B' else 'B'
def can_capture(b,t,att,turn_att=True,depth=40,extra=()):
    """att가 t의 돌을 잡을 수 있는가 (활로 좁히기 탐색)."""
    if t not in b.g: return True
    if depth==0: return False
    lib=b.libs(t); d=other(att)
    if turn_att:
        if len(lib)==1:
            return b.legal(att,next(iter(lib)))
        if len(lib)>2 and not extra: return False
        for m in set(lib)|set(extra):
            c=b.copy()
            try: c.play(att,m)
            except Illegal: continue
            if can_capture(c,t,att,False,depth-1): return True
        return False
    if len(lib)>2: return False
    mv=set(lib)
    for p in b.group(t):
        for q in b.nb(p):
            if b.g.get(q)==att and len(b.libs(q))==1: mv|=b.libs(q)
    for m in mv:
        c=b.copy()
        try: c.play(d,m)
        except Illegal: continue
        if not can_capture(c,t,att,True,depth-1): return False
    return True

def seq(b,moves,first='B'):
    c=first
    for m in moves.split():
        if m!='pass': b.play(c,m)
        else: b.ko=None
        c=other(c)
