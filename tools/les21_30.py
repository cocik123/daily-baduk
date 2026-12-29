from base2 import *
from solver import *
G9="E5 E3 C4 G5 G7 D4 D5 C3 B3 B4 B5 B2 A4 A3 B4 E4 F5 F4 G6 H6 H7 H5 F6 J7 J8 J6".split()
G13="K10 D4 K4 D10 F3 C6 H3 H11 L8 F11 J11 H10 H9 G9 G8 F9 H8 G10 F8 E8 F7 E6 F5 E3 F4 E5 E2 D2 F2 J12 K12 H12 J10 F6 G6 E1 F1 D1 J13 H13 K13 E7 E4".split()
def pos(moves,n=9):
    b=Board(n=n); c='B'
    for m in moves: b.play(c,m); c=other(c)
    return b
def S(b): return dict(B=st(b,'B'),W=st(b,'W'))
def rnd(k,w,h,p=.5,n=9):
    x0,y0=R.randint(0,n-w),R.randint(0,n-h); cs=[(x0+i,y0+j) for i in range(w) for j in range(h)]; b=Board(n=n); b.g={q:('W' if R.random()<p else 'B') for q in R.sample(cs,k)}
    return b if all(b.libs(q) for q in b.g) else None
def grps(b,c): 
    seen=set(); r=[]
    for p in sorted(b.g):
        if b.g[p]==c and p not in seen: z=b.group(p); seen|=z; r.append(z)
    return r
def tr(b,c,p):
    d=b.copy()
    try: return d,d.play(c,p)
    except Illegal: return None,None
def far(b,k,d=2):
    z=[(x,y) for x in range(b.n) for y in range(b.n) if all(abs(x-p[0])+abs(y-p[1])>=d for p in b.g)]; return R.sample(z,k) if len(z)>=k else None
def pile(l,want,make):
    n=t=0
    while n<want:
        t+=1; assert t<400000,(l,"문제를 못 찾음"); n+=bool(make())
SEED=[("A5 B5 C5 D5 E5 F5 F4 F3 E3 F2 D2 F1 D1","A4 B4 C4 D4 E4 B3 D3 C2 E2 C1"),("A5 B5 C5 D5 E5 F5 F4 F3 F2 F1","A4 B4 C4 D4 E4 E3 E2 D2 C2 C1"),("A3 B3 C3 D3 E3 F3 F2 F1","A2 B2 C2 D2 E2")]
WANT24=[1,1,2,2,4,6]
def closed(b): return len(b.territory()['N'])<2 and all(len(b.libs(p))>1 for p in b.g) and all(sum(1 for _ in grps(b,c))<=3 for c in 'BW')
def sizes(l,wants,q,secs=25):
    """끝내기 크기: 한 자리에 누가 먼저 두느냐로 갈리고, 둔 뒤에는 단수가 없고 주인 없는 자리(공배, 0집)는 많아야 하나인 모양.
    더 받아야 할 곳이 없는지는, 상대가 그 집 어디에 두어도 돌을 따내거나 단수로 몰지 못하는지로 확인한다."""
    import time
    wants=list(wants); t0=time.time(); used=set()
    def quiet(d,ko):
        for c in 'BW':
            for m in d.territory()[other(c)]|d.territory()['N']:
                e,x=tr(d,c,m)
                if e is None: continue
                if x: return False
                if len(e.libs(m))==1: continue
                if any(len(e.libs(p))==1 for p in e.g if e.g[p]!=c): return False
        return True
    while wants:
        assert time.time()-t0<secs,(l,"못 찾은 크기",wants)
        b=Board(*R.choice(SEED)); area=[(x,y) for x in range(6) for y in range(4)]
        for p in R.sample(area,R.randint(0,3)):
            z=R.choice(['','B','W']); b.g.pop(p,None)
            if z: b.g[p]=z
        if any(not b.libs(p) for p in b.g) or closed(b) and not any(len(b.libs(p))<2 for p in b.g): continue
        ok=[]
        for p in area:
            if p in b.g or len(ok)>1: continue
            e=[]
            for c in 'BW':
                d,x=tr(b,c,p)
                if d is None or d.ko or not closed(d): break
                t=terr(d); e.append((t['B']+(len(x) if c=='B' else 0),t['W']+(len(x) if c=='W' else 0),len(x),d))
            if len(e)==2: ok.append((p,e))
        if len(ok)!=1: continue
        p,(u,z)=ok[0]; s=(u[0]-u[1])-(z[0]-z[1]); key=repr(sorted(b.g.items()))
        if s not in wants or key in used or not(quiet(u[3],0) and quiet(z[3],0)): continue
        used.add(key); wants.remove(s); cap=u[2] or z[2]
        numq(l,q,f"흑이 두면 흑 {u[0]}집, 백 {u[1]}집이고 백이 두면 흑 {z[0]}집, 백 {z[1]}집이에요{'(따낸 돌도 한 집씩 넣었어요)' if cap else ''}. 흑백 집의 차이가 두 경우에 {s}집 달라져요. "+("돌을 따내면 돌 한 집과 빈자리 한 집이 함께 움직여서 커져요." if cap else "한쪽 결과만 보면 상대가 얻을 집을 막은 몫을 놓쳐요."),s,B=st(b,'B'),W=st(b,'W'),x={p:"가"},k=R.randint(0,7))
def l21():
    rc=lambda q:sum(abs(x-P(q)[0])+abs(y-P(q)[1])<=4 for x in range(9) for y in range(9))
    for t in("E5 G3 C7","E4 G7 B2","E5 E2 C3"):
        t=sorted(t.split(),key=rc,reverse=True); add(21,"빈 9줄 판이에요. 선을 따라 네 걸음 안에 닿는 자리가 가장 많은 곳은?",f"이곳은 {rc(t[0])}곳에 닿고, 다른 두 곳은 {rc(t[1])}곳과 {rc(t[2])}곳이에요. 판의 끝이 길을 잘라서 가장자리로 갈수록 줄어요. 가까운 돌이 많으면 끊기거나 쫓길 때 도움을 받기 쉬워요.",c=t)
    b=Board(" ".join("D%d"%i for i in range(1,10))," ".join("E%d"%i for i in range(1,10)))
    add(21,"두 벽을 흑에게 유리하게 한 줄씩 옮기면, 흑백 집의 차이는 몇 집 달라질까요?","흑집이 9집 늘고 백집이 9집 줄어서 18집이 움직여요. 경계에서는 내 몫과 상대 몫이 함께 바뀌기 때문에 변화가 두 배예요.",["9집","18집","27집"],1,keep=True,**S(b))
    for _ in range(4): winq(21,near(R),"경계가 모두 닫혔고 따낸 돌은 없어요. 덤 6집반이면 누가 이겼을까요?","흑 {b}집, 백 {w}집이에요. 백에 덤을 더하면 {k}집반이라 {r}이에요. 덤은 먼저 두는 흑의 이득을 메워 주는 집이에요.")
    def urg():
        b=rnd(R.randint(9,13),5,4,.6)
        if not b: return
        z=[g for g in grps(b,'B') if len(b.libs(min(g)))==1]
        if len(z)!=1 or len(z[0])<2 or any(len(b.libs(min(g)))<2 for g in grps(b,'W')): return
        p=next(iter(b.libs(min(z[0])))); d,x=tr(b,'B',p); o=far(b,2)
        if d is None or not o or len(d.libs(p))<3: return
        return add(21,"흑 차례예요. 가장 먼저 둘 곳은?",f"흑 {len(z[0])}개가 단수예요. 넓은 자리는 다음에도 남지만, 잡힐 돌은 지금 살리지 않으면 사라져요. 그래서 급한 곳이 넓은 곳보다 먼저예요.",c=[p]+o,**S(b))
    pile(21,3,urg)
def l22():
    for a,o in(("G3","H4 H2 N6"),("K3","J4 K2 D7"),("H3 M3","G4 K2 P7")): add(22,"백 돌의 비스듬한 중앙 쪽을 짚어 땅이 부풀지 못하게 누르는 어깨짚기 자리는?","백은 3선이고 이 자리는 비스듬히 한 줄 높은 4선이에요. 안으로 들어가지 않아서 달아날 하늘이 열려 있어요. 적게 줄이는 대신 위험도 적어요. 일본어로 肩ツキ(가타쓰키)예요.",W=a,c=o,n=19,v=("A1","R10"),k=R.choice([0,1,4]))
    add(22,"흑 1처럼 상대 땅 안에 들어가 살려는 수를 무엇이라고 할까요?","침입(侵入)이에요. 안에서 두 집을 내거나 바깥의 내 돌과 이어져야 살아요. 성공해도 상대는 바깥에 벽을 얻어요.",["침입","삭감","벌림"],W="D4 F3",B="C3",x={"C3":1},n=19,v=("A1","K9"))
    add(22,"흑 1처럼 바깥에서 눌러 상대 땅을 줄이는 수를 무엇이라고 할까요?","삭감(削減)이에요. 텐트 안에 들어가지 않고 지붕을 눌러 낮추는 셈이라, 잡힐 위험이 작아요.",["삭감","침입","굳힘"],B="K4",W="L3 O3",x={"K4":1},n=19,v=("G1","R9"))
    e=enclose("A1 A2 A3 B1 B2 B3 C1 C2 C3"); e.g={p:c for p,c in e.g.items() if c=="B"}; reg="A1 A2 A3 B1 B2 B3 C1 C2 C3"
    for q in reg.split():
        d=e.copy(); d.play('W',q); assert solve(d,q,reg,'B','B')
    add(22,"흑이 귀의 아홉 자리를 꽉 둘러쌌어요. 백이 먼저 들어오면 살 수 있을까요?","살 수 없어요. 아홉 자리 어디로 들어와도 흑이 바르게 받으면 잡혀요(모든 수순을 펼쳐 확인했어요). 그러니 미리 지키지 않고, 들어온 다음에 받아도 돼요.",["살 수 없다","살 수 있다"],B=st(e,'B'),v=("A1","F6"),g=reg)
    d=e.copy(); d.play('W',"B2"); gd=[m for m in Solver(d,"B2",reg,'B').good(d,'B') if m!='pass']; print("22 받는 수",gd)
    bad=[m for m in reg.split() if m!="B2" and m not in gd]
    if bad: add(22,"백이 흑의 귀 안에 들어왔어요. 흑이 백을 잡으려면 어디에 둘까요?","넓이를 줄여서 백이 두 집을 내지 못하게 하는 자리예요. 다른 후보에 두면 백이 살 길을 얻어요. 후보마다 끝까지 펼쳐 확인했어요.",B=st(e,'B'),W="B2",c=[gd[0]]+R.sample(bad,min(2,len(bad))),v=("A1","F6"))
    add(22,"상대 땅 안에 두 집을 낼 넓이도, 이을 내 돌도 없어요. 어떻게 줄일까요?","바깥에서 누르는 삭감이에요. 안에서 살려다 잡히면 상대 집만 늘어요. 침입은 살 넓이나 이을 돌이 있을 때 생각해요.",["바깥에서 삭감한다","안으로 침입한다","내 집을 메운다"])
    add(22,"이대로 끝나면 지는 바둑이에요. 성공할 확률이 낮은 침입은 어떨까요?","실패해도 어차피 질 바둑이라 시도할 까닭이 있어요. 거꾸로 이기고 있을 때는 같은 침입이 필요 없는 모험이에요.",["시도할 까닭이 있다","확률이 낮으니 하지 않는다"])
def l23():
    for kk in(0,5,3): add(23,"흑 1의 이름은?","젖히기예요. 상대 돌의 머리 쪽을 비스듬히 막아 활로를 줄여요. 대신 비스듬한 두 돌 사이가 끊길 수 있어요. 일본어 ハネ(하네), 영어로도 hane예요.",["젖히기","늘기","끊기"],B="E5 F6" if kk<5 else "D4 D5 E6",W="F5" if kk<5 else "E4 E5",x={"F6" if kk<5 else "E6":1},k=kk)
    for kk in(1,6): add(23,"흑 1의 이름은?","늘기예요. 내 돌 옆에 곧게 붙여서 이음매가 없어요. 상대 활로를 줄이지는 못하지만 끊길 걱정이 없는 안전한 길이에요.",["늘기","젖히기","끊기"],B="E5 E6" if kk<6 else "C4 D4 E4",W="F5" if kk<6 else "D3 C3",x={"E6" if kk<6 else "E4":1},k=kk)
    for kk in(0,7): add(23,"흑 1의 이름은?","끊기예요. 백 돌이 비스듬히 놓인 사이로 들어가 두 토막으로 나눠요. 상대는 돌볼 돌이 둘이 돼요.",["끊기","늘기","젖히기"],B="E4 D5" if kk<7 else "C4 D5 D3",W="D4 E5" if kk<7 else "D4 C5 E3",x={"D5":1},k=kk)
    for bb,ww,c in(("E4 E5","F4 F5","F6 D5 C3"),("D5 D6 E3","E5 E6 F3","E7 C5 H8"),("C3 C4 C5","D3 D4 D5","D6 B4 G7")):
        b=Board(bb,ww); w0=ww.split()[1]; l0=b.nlib(w0); d,_=tr(b,'B',c.split()[0]); l1=d.nlib(w0)
        for z in c.split()[1:]: assert tr(b,'B',z)[0].nlib(w0)==l0
        assert l1==l0-1
        add(23,"나란히 선 백 돌의 머리를 젖혀 활로를 줄이는 자리는?",f"돌의 머리를 막으면 백의 활로가 {l0}개에서 {l1}개로 줄어요. 나란히 선 돌은 앞으로 나아가며 활로를 늘리는데, 머리를 막히면 옆으로 돌아가야 해서 한 걸음 늦어요.",B=bb,W=ww,c=c,k=R.randint(0,7))
    b=Board("E5 F6","F5 G6"); add(23,"흑이 젖힌 뒤 백이 받았어요. 흑의 끊기는 자리를 이으세요.","비스듬한 두 돌은 이을 자리가 둘인데, 하나는 이미 백이 차지했어요. 남은 하나를 이으면 한 덩어리가 돼요. 비워 두면 백이 끊어 두 토막이 나요.",tap="E6",h="두 흑 돌에 함께 닿는 빈자리를 찾아보세요.",k=2,**S(b))
    b=Board("D4 F4 G3","F3 G4"); d,_=tr(b,'W',"G5"); assert (b.nlib("G4"),d.nlib("G4"))==(2,4)
    add(23,"맞끊긴 모양에서 백이 1로 늘었어요. 이쪽 백의 활로는 2개에서 몇 개가 됐을까요?","4개예요. 맞끊기면 양쪽 모두 활로가 적어요. 한쪽을 늘어 튼튼하게 하면 다른 쪽을 돌볼 여유가 생겨요. 그래서 “맞끊으면 늘어라”라는 말이 있어요.",["3개","4개","5개"],1,keep=True,x={"G5":1},**S(d))
    add(23,"젖히면 끊길 것 같고, 끊긴 뒤가 자신 없어요. 무난한 선택은?","늘기예요. 활로가 줄지 않고 이음매도 없어요. 가까이에 내 돌이 많으면 젖히고, 상대 돌이 많으면 느는 것이 기준이에요.",["늘기","그래도 젖히기","손을 뺀다"])
def l24():
    sizes(24,WANT24,"‘가’는 남은 마지막 끝내기예요. 몇 집짜리일까요?")
    s=dict(B="B6 C6 C5 D5 E5 F5 G5 H5 J5 J4 J3 J2",W="B5 B4 C4 D4 E4 F4 G4 H4 H3 H2"); b=pos([]); b.g=Board(**s).g; 
    for c,m in zip("BWB",("H1","G1","J1")): b.play(c,m)
    d=b.copy(); d.play('B',"G2"); assert d.nlib("G1")==1
    add(24,"흑 1, 백 2, 흑 3까지 두었어요. 백은 다음에 받아야 할까요?","받아야 해요. 내버려 두면 흑이 끊어서 백 2가 단수가 돼요. 두고 나서 다시 내 차례가 오는 이런 끝내기가 선수(先手, 센테)예요.",["받아야 한다. 흑의 선수","안 받아도 된다. 흑의 후수"],x={"H1":1,"G1":2,"J1":3},v=("A1","J7"),f='w',r="pass G2",**S(b))
    b.g=Board(**s).g
    for c,m in zip("BWB",("A5","A4","A6")): b.play(c,m)
    add(24,"흑 1, 백 2, 흑 3까지 두었어요. 백은 다음에 받아야 할까요?","안 받아도 돼요. 백에게 끊길 약점이 없어서 백은 다른 큰 곳에 둘 수 있어요. 이득은 봤지만 차례를 내줬으니 후수(後手, 고테)예요.",["안 받아도 된다. 흑의 후수","받아야 한다. 흑의 선수"],x={"A5":1,"A4":2,"A6":3},v=("A1","J7"),**S(b))
    add(24,"상대가 선수로 둘 자리를 내가 미리 후수로 막는 끝내기는?","역끝내기예요. 상대가 차례를 잃지 않고 얻을 이득을 없애기 때문에, 흔히 같은 크기 후수의 두 배로 쳐요.",["역끝내기","양선수","후수 끝내기"])
    add(24,"누가 두어도 선수인 끝내기(양선수)가 보이면?","먼저 두는 쪽이 차례를 잃지 않고 이득만 가져가요. 그래서 보이면 바로 두는 가장 급한 끝내기예요.",["바로 둔다","맨 마지막에 둔다","상대가 두기를 기다린다"])
def l25():
    b=pos(G9[:10]); add(25,"백 1이 끊어 왔어요. 흑이 이 돌을 단수로 모는 자리는?","백 1의 활로는 두 개예요. 중앙 쪽을 막으면 1선 쪽 하나만 남아요. 1선으로 달아나도 활로가 잘 늘지 않아서 잡기 쉬워요.",c="B5 E4 H4",x={"B4":1},**S(b))
    b=pos(G9[:12]); add(25,"백이 돌 하나를 버리고 다른 곳을 두었어요. △ 백을 따내세요.","마지막 활로를 막으면 따내요. 대신 백은 그사이 두 수를 두어 경계를 굳혀요. 돌 하나를 주고 차례를 얻는 작전이에요.",tap="A4",m="B4",h="백의 활로가 하나만 남은 자리를 찾아보세요.",**S(b))
    b=pos(G9[:14]); assert b.nlib("B3")==1; d,_=tr(b,'B',"B4"); assert d.nlib("B3")>=3
    add(25,"백이 △ 흑을 단수로 몰았어요. 살려 보세요.","조금 전 백을 따낸 자리에 이으면 활로가 늘어요. 백은 단수를 치면서 경계를 굳혔으니 선수를 얻은 셈이에요.",tap="B4",m="B3",h="△ 돌의 마지막 활로를 찾아보세요.",**S(b))
    b=pos(G9[:22]); add(25,"흑 차례예요. 안쪽을 지킬까요, 경계를 밀까요? 가장 큰 곳은?","1선 끝내기로 흑집이 1집 늘고 백집이 1집 줄어 2집이 움직여요. 안쪽은 백이 들어와도 축으로 잡을 수 있어서 지킬 필요가 없었어요.",c="J6 F6 C7",r="J6 J5 J7",**S(b))
    b=pos(G9); t=terr(b); assert (t['B'],t['W'],b.cap)==(30,26,{'B':1,'W':0})
    winq(25,b,"경계가 닫혔어요. 백 돌 하나가 따였고 덤은 6집반이에요. 결과는?","흑 {b}집, 백 {w}집이에요. 따인 돌은 따인 쪽 집에서 하나를 빼니 백은 25집이고, 덤을 더하면 31집반이에요. {r}이에요.",cap=(1,0))
    b=pos(G9[:22]); b.play('W',"F6"); lb=sorted(b.libs(P("F6"))); good=[p for p in lb if (lambda d:d and can_capture(d,P("F6"),'B',False))(tr(b,'B',p)[0])]; print("25 축",[nm(p) for p in lb],[nm(p) for p in good])
    add(25,"백 1이 흑집 안으로 들어왔어요. 흑은 이 돌을 잡을 수 있을까요?","잡을 수 있어요. 단수를 이어 치면 판의 끝에서 막히는 축이에요. 그래서 미리 지키지 않고, 들어온 다음에 받아도 되는 자리예요.",["잡을 수 있다","잡을 수 없다"],x={"F6":1},r=[good[0]],**S(b))
    add(25,"불안한 곳을 지키기 전에 스스로 물어볼 것은?","들어와도 문제가 없으면 그 한 수로 다른 큰 곳을 둘 수 있어요. 필요 없는 지킴은 2집짜리 보험료를 낸 것과 같았어요.",["상대가 들어오면 정말 문제가 되나?","가장 넓은 곳은 어디인가?","상대가 몇 급인가?"])
def l26():
    N_={"입구자":("D4 E5","口(입 구)를 닮은 한 칸짜리 네모예요. 이을 자리가 둘이라 한 수로는 끊기지 않아요."),"한 칸":("D4 D6","곧은 줄에서 빈자리가 하나예요. 빠르기와 튼튼함의 가운데쯤이라 달아날 때 많이 써요."),"날일자":("D4 E6","日(날 일)을 닮은 두 칸짜리 네모예요. 일본어로는 장기의 桂馬에서 온 ケイマ(게이마)이고, 체스의 나이트와 같은 걸음이에요."),"두 칸":("D4 D7","곧은 줄에서 빈자리가 둘이에요. 빨리 넓히지만 그만큼 엷어요."),"눈목자":("D4 E7","目(눈 목)을 닮은 세 칸짜리 네모예요. 멀리 가는 만큼 끊기기 쉬워요."),"쌍립":("D4 E4 D6 E6","두 점씩 한 칸 띄워 마주 섰어요. 이을 자리가 둘이라 한 수로는 끊을 수 없어요.")}
    for t,(s_,w) in N_.items(): add(26,"두 돌 사이의 모양을 무엇이라고 할까요?" if t!="쌍립" else "이 모양을 무엇이라고 할까요?",w,[t]+R.sample([z for z in N_ if z!=t],3),B=s_,k=R.randint(0,7))
    for a_ in(("B2 C3","F2 F4","C7 D9"),("G7 H8","B6 C8","E2 E4")):
        x={}; ls="가나다"; o=list(a_); R.shuffle(o)
        for i,z in enumerate(o):
            for p in z.split(): x[p]=ls[i]
        i=o.index(a_[0]); add(26,"백이 한 수로는 절대 끊을 수 없는 짝은?","입구자예요. 이을 자리가 두 곳이라, 백이 하나를 막으면 흑이 다른 하나를 이어요. 중요한 회선을 둘로 까는 이중화와 같은 원리예요.",list(ls),i,keep=True,B=" ".join(o),x=x)
    add(26,"백 1이 끊으러 왔어요. △ 두 돌을 이으세요.","이을 자리가 둘이었으니 남은 하나를 이으면 돼요. 길이 둘이면 한 수로는 끊을 수 없어요.",tap="E4",B="D4 E5",W="D5",x={"D5":1},m="D4 E5",h="두 돌에 함께 닿는 빈자리를 찾아보세요.")
    add(26,"백 1이 쌍립 사이로 들어왔어요. △ 돌들을 이으세요.","사이의 빈자리가 둘이라 백이 하나를 차지해도 다른 하나가 남아요. 그래서 쌍립은 꼭 지켜야 할 곳에 써요.",tap="E5",B="D4 E4 D6 E6",W="D5",x={"D5":1},m="D4 E4 D6 E6",h="네 돌 사이에 남은 빈자리를 찾아보세요.")
    add(26,"“쫓을 때는 ○○○, 달아날 때는 ○ ○.” 알맞은 짝은?","쫓는 쪽은 비스듬히 앞질러 길을 막는 날일자, 달아나는 쪽은 잘 안 끊기는 한 칸이에요. 일본어로 追うはケイマ、逃げるは一間(오우와 게이마, 니게루와 잇켄)이에요.",["날일자, 한 칸","한 칸, 날일자","눈목자, 두 칸"])
def l27():
    for s_ in("D5 E5 F5","D5 E5 E4","C5 D5 E5 F5","D4 E4 D5 E5","C4 D4 D5 E5","C4 D4 E4 C5 E5 D6 C6 D5"):
        b=Board(s_); k_=b.nlib(s_.split()[0]); n_=len(s_.split()); numq(27,"이 흑 돌의 활로는 몇 개일까요?",f"{k_}개예요. "+("곧게 늘어서면 겹치는 활로가 없어서 가장 많아요." if k_==2*n_+2 else "돌이 꺾이거나 뭉치면 한 빈자리를 여러 돌이 함께 쓰거나 서로 막아요. 그래서 "+f"곧게 놓은 {n_}개({2*n_+2}개)보다 적어요."),k_,"개",B=s_,k=R.randint(0,7))
    for tri in(("B8 C8 D8 E8","G7 H7 G6 H6","C3 D3 D4 E4"),("H2 H3 H4 H5","B2 C2 B3 C3","C7 D7 D8 E8")):
        o=list(tri); R.shuffle(o); b=Board(" ".join(o)); x={p:"가나다"[i] for i,z in enumerate(o) for p in z.split()}; L_=[b.nlib(z.split()[0]) for z in o]; i=o.index(tri[0]); assert L_[i]==max(L_) and L_.count(max(L_))==1
        add(27,"셋 다 돌 네 개예요. 활로가 가장 많은 모양은?","‘가’는 %d개, ‘나’는 %d개, ‘다’는 %d개예요. 곧은 모양은 활로를 나눠 쓰지 않아요. 같은 돌 수라면 활로가 많은 모양이 튼튼해요."%tuple(L_),list("가나다"),i,keep=True,B=" ".join(o),x=x)
    o=["C3 C2 D2","G7 G6 H7","C7 D7 D8"]; add(27,"돌 셋 가운데 빈삼각이 아닌 것은?","이것은 꺾인 안쪽에 백이 있어요. 그래서 끊기지 않으려고 꼭 필요했던 이음이에요. 나머지 둘은 안쪽이 비어 있어, 이미 이어진 돌을 한 번 더 이은 낭비예요.",list("가나다"),1,keep=True,B=" ".join(o),W="H6",x={p:"가나다"[i] for i,z in enumerate(o) for p in z.split()})
    for bb,c,e_ in(("D5 E4 F5","E5 C6 G3","E6"),("C3 D4 C5","C4 E5 B7","B4")):
        b=Board(bb); d,_=tr(b,'W',c.split()[0]); assert d.nlib(c.split()[0])==1
        add(27,"백이 들어가면 바로 따이는 자리는?","흑 셋이 입을 벌린 호구(虎口)의 안쪽이에요. 들어가면 활로가 하나뿐이라 바로 따내요. 그래서 세 돌은 이어진 것과 비슷하고, 가운데는 집이 되기도 쉬워요.",B=bb,c=c,f='w',r=[c.split()[0],e_])
    add(27,"흑이 백 하나를 네 돌로 둘러싸 따낸 모양이에요. 이름은?","빵때림이에요. 돌이 겹치지 않고 사방으로 뻗고, 가운데에 집도 있어요. 일본에는 ポン抜き三十目(폰누키 산주모쿠)라는 말이 있을 만큼 힘찬 모양이에요.",["빵때림","포도송이","빈삼각"],B="D5 E4 F5 E6")
def l28():
    def cuts(b,c):
        """c색을 두 덩어리로 끊는 자리: 비스듬한 두 돌, 한쪽은 상대가 차지, 남은 자리가 두 덩어리의 유일한 이음"""
        r={}
        for p in st(b,c):
            for dx in(1,-1):
                q=(p[0]+dx,p[1]+1)
                if b.g.get(q)!=c or q in b.group(p): continue
                a_,z=(p[0]+dx,p[1]),(p[0],p[1]+1)
                for u,v in((a_,z),(z,a_)):
                    if b.g.get(u)==other(c) and v not in b.g and b.libs(p)&b.libs(q)=={v}: r[v]=(p,q)
        return r
    def cut():
        b=rnd(R.randint(8,11),5,4,.55)
        if not b or any(len(b.libs(p))<2 for p in b.g): return
        r=cuts(b,'W')
        if len(r)!=1: return
        v,(p,q)=next(iter(r.items())); d,x=tr(b,'B',v)
        if d is None or x or len(d.libs(v))<2 or can_capture(d,v,'W') or len(b.group(p))+len(b.group(q))<4: return
        return add(28,"백의 끊기는 자리를 찾아 끊으세요.","비스듬한 두 백 돌은 이을 자리가 둘인데 하나는 흑이 차지했어요. 남은 하나를 흑이 두면 백은 두 토막이 돼요. 약점은 이렇게 이을 자리가 하나만 남은 곳에 생겨요.",tap=v,h="비스듬히 선 두 백 돌을 보고, 이을 자리가 하나만 남은 곳을 찾아보세요.",**S(b))
    pile(28,5,cut)
    def tie():
        b=rnd(R.randint(8,11),5,4,.45)
        if not b or any(len(b.libs(p))<2 for p in b.g): return
        r=cuts(b,'B')
        if len(r)!=1 or cuts(b,'W'): return
        v,(p,q)=next(iter(r.items())); d,_=tr(b,'W',v)
        if d is None or len(d.libs(v))<2: return
        hg=[]; no=[]
        for m in b.nb(v):
            if m in b.g: continue
            e_,_=tr(b,'B',m)
            if e_ is None: continue
            z,_=tr(e_,'W',v)
            if (z is None or len(z.libs(v))==1) and len(e_.libs(m))>=3: hg.append(m)
        no=[(i,j) for i in range(9) for j in range(9) if (i,j) not in b.g and 2<=abs(i-v[0])+abs(j-v[1])<=4]
        no=[m for m in no if (lambda e_:e_ and (lambda z:z and len(z.libs(v))>=2)(tr(e_,'W',v)[0]))(tr(b,'B',m)[0])]
        if not hg or len(no)<2: return
        u=hg[0]; return add(28,"흑의 끊기는 자리를 호구로 지키는 곳은?","여기에 두면 백이 끊으러 들어와도 활로가 하나뿐이라 바로 따낼 수 있어요. 직접 잇지 않고도 지키면서 넓이와 집을 얻어요. 튼튼함이 급하면 꽉 이음을 골라요.",c=[u]+R.sample(no,2),m=[p,q],**S(b))
    pile(28,3,tie)
    b=Board("C4 D3 D2 F3 G4 H3 G2","D4 F4 E3 E2 C5"); assert not b.legal('W',"G3") and b.legal('W',"C3")
    add(28,"흑이 한 곳만 지킬 수 있어요. 어디일까요?","이곳을 백이 두면 흑이 두 토막 나요. 다른 곳은 네 이웃이 모두 흑이라 백에게 착수금지예요. 규칙이 이미 지켜 주는 자리에는 둘 필요가 없어요.",c="C3 G3",v=("A1","J7"),**S(b))
    add(28,"백 1이 한 칸 사이를 들여다봤어요. 흑이 이을 자리는?","받지 않으면 백이 뚫고 들어와 정말로 끊겨요. 한편 백은 흑의 약점을 단단하게 고쳐 준 셈이라, 들여다보기는 필요한 때까지 아껴 둬요.",tap="D5",B="D4 D6",W="C5",x={"C5":1},h="두 흑 돌 사이의 빈자리를 보세요.",k=5)
def l29():
    def two():
        b=rnd(R.randint(13,18),7,5,.6)
        if not b: return
        z=[g for g in grps(b,'B') if len(b.libs(min(g)))==1]
        if len(z)!=2 or any(len(b.libs(min(g)))<2 for g in grps(b,'W')): return
        z.sort(key=len,reverse=True); u,w=len(z[0]),len(z[1]); ps=[next(iter(b.libs(min(g)))) for g in z]
        if u-w<1 or ps[0]==ps[1]: return
        for p in ps:
            d,_=tr(b,'B',p)
            if d is None or len(d.libs(p))<3: return
        if len(tr(b,'B',ps[0])[0].group(ps[0]))!=u+1 or len(tr(b,'B',ps[1])[0].group(ps[1]))!=w+1: return
        return add(29,"흑 돌 두 무리가 단수예요. 돌 값만 견주면 어디를 살리는 것이 클까요?",f"이쪽은 {u}개, 다른 쪽은 {w}개예요. 돌 하나를 잃으면 돌과 빈자리로 2집이니 {2*u}집과 {2*w}집이에요. 둘 다 살릴 수 없을 때는 잃는 크기를 견줘요.",c=ps,**S(b))
    pile(29,5,two)
    for s_ in("C4 D4 E4","C4 D4 E4 F4 G4"): k_=len(s_.split()); numq(29,f"이 백 돌 {k_}개를 통째로 잃으면, 돌과 빈자리만 세어 몇 집을 잃을까요?",f"따인 돌 {k_}집과 빈자리 {k_}집으로 {2*k_}집이에요. 약한 돌에 자꾸 보태면 이렇게 버리기 어려운 무거운 돌이 돼요.",2*k_,W=s_,v=("A2","J7"))
    add(29,"다음 가운데 버리기 가장 어려운 돌은?","상대를 끊고 있는 돌을 잃으면 상대가 이어져요. 수가 적어도 하는 일이 크면 귀한 돌이고, 이런 돌을 요석(要石)이라고 해요.",["상대를 끊고 있는 돌 하나","할 일을 마친 돌 셋","귀에 떨어진 돌 둘"])
    add(29,"백 돌 하나를 공격하고 싶은데, 백이 쉽게 버릴 것 같아요. 먼저 할 일은?","버려도 되는 돌은 공격해도 받지 않아요. 돌을 보태게 해서 버리기 아까워지면 그때 쫓아요.",["무겁게 만든다","바로 둘러싸서 잡는다","내 집을 메운다"])
    add(29,"약한 돌에 이미 다섯 수를 썼어요. 한 수를 더 넣을지 정하는 기준은?","이미 쓴 수는 돌아오지 않아요. 투자의 매몰 비용과 같아서, 앞으로 무엇이 좋아지는지만 물어야 해요.",["지금 한 수로 앞으로 무엇이 좋아지나","지금까지 쓴 다섯 수가 아깝나","돌이 몇 개나 모였나"])
def l30():
    for (bb,ww),c in((("K10 K4","D4"),"D10 G4 G7"),(("D4 K10","D10"),"K4 D7 G7"),(("K4 D10","K10 G4"),"D4 K7 G8")): add(30,"13줄 판이에요. 적은 돌로 집이 되는 순서에 맞는 다음 자리는?","마지막 남은 빈 귀예요. 귀는 판의 끝이 두 면을 막아 줘서 나는 두 면만 막으면 돼요. 그래서 귀, 변, 중앙 순서로 둬요. 약한 돌이 생기면 그곳이 먼저예요.",B=bb,W=ww,c=c,n=13)
    for z,o,t,w in((("A1","귀"),6,"귀","두 면"),(("F1","변"),9,"변","세 면"),(("F6","중앙"),12,"중앙","네 면")):
        x0,y0=P(z[0]); a_={(x0+i,y0+j) for i in range(3) for j in range(3)}; b=Board(n=13); sd={q for p in a_ for q in b.nb(p)}-a_; assert len(sd)==o
        add(30,"칠한 아홉 자리를 내 집으로 만들려면, 곁의 몇 곳을 막아야 할까요?",f"{t}에서는 {w}을 직접 막아야 해서 {o}곳이에요. 귀는 6곳, 변은 9곳, 중앙은 12곳이라 같은 집에 중앙은 귀의 두 배가 들어요.",["6곳","9곳","12곳"],["6곳","9곳","12곳"].index(f"{o}곳"),keep=True,g=a_,n=13)
    b=pos(G13[:5],13); add(30,"흑 5처럼 상대의 귀 돌에 다가가는 수의 이름은?","걸침이에요. 상대가 귀를 혼자 다 갖지 못하게 해요. 일본어로 カカリ(가카리)예요.",["걸침","벌림","굳힘"],n=13,x={"F3":5},**S(b))
    b=pos(G13[:7],13); add(30,"흑 7처럼 변을 따라 간격을 두고 두는 수의 이름은?","벌림이에요. 내 돌이 쉴 자리를 만들어 쫓기지 않게 해요. 일본어로 ヒラキ(히라키)예요.",["벌림","걸침","끊기"],n=13,x={"H3":7},**S(b))
    add(30,"귀, 변, 중앙 순서로 두는 까닭은?","중앙은 사방으로 뻗기에는 가장 좋지만 집을 짓기에는 네 면을 막아야 해서 비싸요. 가치의 순서가 아니라 적은 돌로 확실해지는 순서예요.",["적은 돌로 집이 확실해져서","중앙은 쓸모가 없어서","규칙으로 정해져서"])
