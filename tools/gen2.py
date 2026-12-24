"""21~50강 문제를 강마다 따로(동시에) 만들어 ../data2.js에 담는다. 규칙·답 검사에 걸리면 그 강에서 멈추고 파일을 쓰지 않는다.
python gen2.py  (강 번호를 주면 그 강만 시험 삼아 만들고 파일은 쓰지 않는다)"""
import sys,os,json,time,io,contextlib
from concurrent.futures import ProcessPoolExecutor,as_completed
def one(l):
    import base2,les21_30,les31_50
    base2.R.seed(l*101); t=time.time(); out=io.StringIO()
    with contextlib.redirect_stdout(out): getattr(les21_30 if l<=30 else les31_50,f"l{l}")()
    return l,base2.OUT[:],time.time()-t,out.getvalue()
if __name__=="__main__":
    ls=[int(a) for a in sys.argv[1:]] or list(range(21,51)); res={}
    with ProcessPoolExecutor(8,max_tasks_per_child=1) as ex:
        fs={ex.submit(one,l):l for l in ls}
        for f in as_completed(fs):
            try: l,o,t,s=f.result(); res[l]=o; print(f"{l}강 {len(o)}문제 {t:.1f}초 {s.strip()}",flush=True)
            except Exception as e: print(fs[f],"강 실패:",type(e).__name__,e,flush=True)
    if len(res)==len(ls)==30:
        Q=[q for l in sorted(res) for q in res[l]]; [q.pop("lv") for q in Q]
        open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data2.js"),"w",encoding="utf-8",newline="\n").write("// tools/gen2.py가 만든 파일. 직접 고치지 않는다. n 줄 수(없으면 9), v 보여 줄 곳 [x0,y0,x1,y1], c 후보, x 글자, r 정답 수순\nQ.push(\n"+",\n".join(json.dumps(q,ensure_ascii=False,separators=(",",":")) for q in Q)+"\n);\n"); print("모두",len(Q))
