# 🛡️ 보는 안전, 지키는 안전 : 세이프티 포켓북 (Streamlit App)

**POSCO TOWER SONGDO · 전 공종 핵심 안전가이드 (15개 공종 / 120개 수칙 / 136p 최종본)**

현장 작업자 및 관리감독자가 스마트폰과 PC에서 즉시 안전수칙, 전용 일러스트, TBM 체크리스트, 4분 골든타임 비상대응 매뉴얼을 조회하고 전체 PDF를 다운로드할 수 있는 Streamlit 웹 앱입니다.

---

## 주요 기능

- **🏠 전체 공종 마스터 맵**: 15개 공종(Part 01~15)을 4대 분야별 컬러 대시보드로 한눈에 조회
- **📘 안전수칙 포켓북**: 120개 최종 수칙 카드(국·영문 병기 + 최종 일러스트) 슬라이드/목록 열람 및 실시간 키워드·위험도 필터
- **✅ 현장 TBM 체크리스트 모드**: 작업 전 핵심 수칙별 체크박스 점검 및 진행률 확인
- **🚨 비상대응 골든타임 빠른찾기**: Part 14 응급처치/비상대응 10종 원터치 조회
- **🔗 현장 QR 코드 딥링크 지원**: URL 뒤에 `?card=02-01` 또는 `?part=14`를 붙여 설비별 QR 코드 연결 가능
- **📥 최종본 PDF 다운로드**: 136페이지 전체 포켓북 PDF 원클릭 다운로드

---

## 로컬 실행 방법

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

---

## GitHub + Streamlit Community Cloud 배포 방법

1. GitHub에서 새 저장소(Repository)를 생성합니다.
2. 이 폴더에서 원격 저장소를 연결하고 푸시합니다:
   ```bash
   git remote add origin https://github.com/<본인아이디>/<저장소이름>.git
   git push -u origin main
   ```
3. [Streamlit Community Cloud](https://share.streamlit.io) 접속 → **Create app** → GitHub 저장소 선택 → Main file path에 `streamlit_app.py` 입력 → **Deploy!** 클릭.
