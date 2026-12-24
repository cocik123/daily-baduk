// 사활 후보 찾기(빠른 탐색). 답이 하나뿐인 모양을 찾아 적고, gen.py가 solver.py로 처음부터 다시 풀어 확인한다.
// 실행: node find.mjs <씨앗> <시도 횟수> > 후보.json
let s=+process.argv[2]; const TR=+process.argv[3], TAC=!!process.argv[4], SELF=process.argv[4]=='self', LIM=40000;   // tac: 돌이 빽빽한 모양, self: 그중 먹여치기·환격만
const rnd=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const pick=a=>a[Math.floor(rnd()*a.length)];
const SH=[[4,3],[5,2],[3,3],[5,3],[6,2],[4,2],[4,3],[5,3]];
// 구역 안만 센다. wall[i]=1: 공격 쪽 바깥벽에 닿는 자리(벽은 바깥에 활로가 많아 잡히지 않는다)
function geo(w,h,x0){const nb=[],wall=[];for(let j=0;j<h;j++)for(let i=0;i<w;i++){let m=0,k=0;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const x=i+a,y=j+b;if(x>=0&&x<w&&y>=0&&y<h)m|=1<<(x+y*w);else if(x0+x>=0&&x0+x<9&&y>=0)k=1}nb.push(m);wall.push(k)}return{nb,wall,n:w*h}}
function solver(G,t,free){ // free: 0 공격 쪽이 패를 이김, 1 수비 쪽이 이김.  색 0=공격 1=수비
 const{nb,wall,n}=G,id=new Map(),val=[],par=[],cnt=[],turn=[],st=[];
 const grp=(own,p)=>{let g=1<<p,f=g;while(f){const i=31-Math.clz32(f);f&=~(1<<i);const a=nb[i]&own&~g;g|=a;f|=a}return g};
 const alive=(own,all,g,att)=>{let f=g;while(f){const i=31-Math.clz32(f);f&=~(1<<i);if(nb[i]&~all||(att&&wall[i]))return true}return false};
 const play=(A,D,ko,c,p)=>{const b=1<<p;if((A|D)&b||p==ko)return null;let me=c?D:A,op=c?A:D;me|=b;let cap=0,q=nb[p]&op;while(q){const i=31-Math.clz32(q);const g=grp(op,i);q&=~g;if(!alive(op,me|op,g,!c?0:1))cap|=g}op&=~cap;const g=grp(me,p);if(!alive(me,me|op,g,!c))return null;
  let k=31;if(cap&&!(cap&cap-1)&&g==b&&!(!c&&wall[p])){const L=nb[p]&~(me|op);if(L==cap)k=31-Math.clz32(cap)}return c?[op,me,k]:[me,op,k]};
 const add=(A,D,ko,c)=>{if(c==free)ko=31;const k=A+D*65536+(ko+c*32)*4294967296;let i=id.get(k);if(i!==undefined)return i;i=val.length;id.set(k,i);const w=!(D>>t&1);val.push(w?1:0);par.push([]);cnt.push(0);turn.push(c);if(!w)st.push([i,A,D,ko,c]);return i};
 return{play,win(A,D,ko,c){const r=add(A,D,ko,c);const fresh=[];while(st.length){const[i,a,d,k,cc]=st.pop();if(val.length>LIM)return null;let m=0;for(let p=0;p<=n;p++){const z=p==n?[a,d,31]:play(a,d,k,cc,p);if(!z)continue;const j=add(z[0],z[1],z[2],1-cc);par[j].push(i);m++}cnt[i]=m}
  const q=[];for(let i=0;i<val.length;i++)if(val[i])q.push(i);while(q.length){const j=q.pop();for(const p of par[j]){if(val[p])continue;if(!turn[p]||--cnt[p]==0){val[p]=1;q.push(p)}}}return r},val,add}}
const out=[];
for(let T=0;T<TR;T++){const[w,h]=pick(SELF?[[5,3],[7,2],[4,3],[4,4],[6,2],[5,3]]:SH),x0=pick([0,0,2]),G=geo(w,h,x0);const dn=.4+rnd()*.18;let A=0,D=0;for(let i=0;i<G.n;i++){const u=rnd();if(u<(TAC?dn:.42))D|=1<<i;else if(u<(TAC?dn+.16:.58))A|=1<<i}
 const all=A|D,full=(1<<G.n)-1;let e=0;for(let i=0;i<G.n;i++)if(!(all>>i&1))e++;if(TAC?e<2||e>6:e<4||e>8)continue;
 let bad=0,gd=[],ga=0;for(let c=0;c<2;c++){let r=c?D:A;while(r){const i=31-Math.clz32(r);let g=1<<i,f=g,L=0,wl=0;while(f){const k=31-Math.clz32(f);f&=~(1<<k);const o=c?D:A;const a=G.nb[k]&o&~g;g|=a;f|=a;L|=G.nb[k]&~all;wl|=G.wall[k]}r&=~g;if(!(L&L-1)&&!(wl&&!c)&&(c||!SELF||!L)){bad=1;r=0}if(c)gd.push(g);else if(!wl)ga++}}
 if(bad||ga>2||gd.length<1||gd.length>2)continue;const sz=g=>{let k=0;for(;g;g&=g-1)k++;return k};gd.sort((a,b)=>sz(b)-sz(a));if(sz(gd[0])<3)continue;const t=31-Math.clz32(gd[0]);
 for(const first of TAC?[0]:[0,1]){let ans=null,ok=1;for(const free of[0,1]){const S=solver(G,t,free),r=S.win(A,D,31,first);if(r===null){ok=0;break}const good=[];for(let p=0;p<=G.n;p++){const z=p==G.n?[A,D,31]:S.play(A,D,31,first,p);if(!z)continue;if(!!S.val[S.add(z[0],z[1],z[2],1-first)]==!first)good.push(p)}
   if(good.length!=1||good[0]==G.n||(ans!==null&&ans!=good[0])){ok=0;break}ans=good[0]}
  if(ok&&SELF){ // 둔 돌의 활로가 1개인 수(먹여치기·환격)만
   let g=1<<ans,k=g,L=0,wl=0;while(k){const i=31-Math.clz32(k);k&=~(1<<i);const a=G.nb[i]&A&~g;g|=a;k|=a;L|=G.nb[i]&~(all|1<<ans);wl|=G.wall[i]}if(wl||!L||L&L-1)ok=0}
  if(ok)out.push({w,h,x0,A,D,t,kill:!first,ans})}}
console.log(JSON.stringify(out));
