# Tesuji

바둑 문제를 짬짬이 풀며 몸에 익히는 앱입니다. 이름은 手筋(てすじ, 맥)에서 왔습니다.

- 열기: https://cocik123.github.io/daily-baduk/ (폰에서 열고 "홈 화면에 추가")
- 하루 할당량이 없습니다. 하던 데서 이어지고, 다시 볼 문제는 새 문제 사이에 섞여 나옵니다.
- 푼 기록은 폰 안에만 저장됩니다. "전체" 탭에서 백업할 수 있습니다.

## 파일
- `index.html` 화면과 동작, `data.js` 문제, `lessons.js` 강별 핵심과 노션 페이지 주소, `sw.js` 오프라인 저장
- 고칠 때마다 `sw.js`의 버전과 `index.html`의 `?v=` 번호를 함께 올립니다.

## 문제 만들기 (`tools`)
사활 문제는 `find.mjs`가 답이 하나뿐인 모양을 찾고 `gen.py`가 `solver.py`로 처음부터 다시 풉니다. 두 풀이가 다르면 멈춥니다.
```
node find.mjs 1 25000 > 캐시/c1.json          # 씨앗을 바꿔 여러 번. 뒤에 tac(촉촉수), self(먹여치기, 환격)를 붙일 수 있다
python gen.py fast 캐시                        # eyes, box, net도 같은 방법으로. 서로 독립이라 동시에 돌려도 된다
python gen.py merge 캐시                       # → data.js
```
