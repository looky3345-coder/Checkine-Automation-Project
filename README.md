# Vue + FastAPI 기반 테스트 프로젝트

Vue 3와 Python FastAPI를 활용하여 테스트 중인 프로젝트입니다.


## 기술 스택 (Tech Stack)

**Frontend**
- Vue 3 (Composition API)
- Vite
- Vue Router (네비게이션 가드 적용)
- Firebase Authentication (구글 소셜 로그인)

**Backend**
- Python 3.x
- FastAPI
- Uvicorn (ASGI 서버)
- Firebase Admin SDK (토큰 검증)

---

## 주요 기능 (Features)

1. **구글 소셜 로그인 연동 (Firebase)**
   - Firebase Auth를 통해 구글 로그인
   - 프론트엔드에서 발급받은 ID Token을 FastAPI 백엔드에서 검증
2. **세션 관리**
   - `sessionStorage`를 활용하여 브라우저 종료 시 즉시 로그아웃 처리
   - Firebase `browserSessionPersistence` 적용으로 구글 자동 로그인 방지
   - Vue Router의 `beforeEach` 가드를 활용해 비로그인 사용자의 메인 페이지(`/`) 접근 완벽 차단

---

## 프로젝트 폴더 구조 (Directory Structure)

```text
my-project/
│
├── backend/                  # FastAPI 백엔드
│   ├── main.py               # 백엔드 실행 서버 및 API 라우터
│   ├── firebase-key.json     # Firebase Admin 비공개 키
│   └── requirements.txt      # (선택) 파이썬 패키지 목록
│
└── frontend/                 # Vue.js 프론트엔드
    ├── src/
    │   ├── api/
    │   ├── views/
    │   │   ├── Login.vue     # 메인 로그인 페이지 컴포넌트
    │   │   └── Home.vue      # 로그인 성공 시 띄워줄 메인 페이지
    │   ├── router/
    │   │   └── index.js      # 페이지 경로 및 라우터 보안 가드 설정
    │   ├── firebase.js       # Firebase 초기화 및 환경설정 파일
    │   ├── App.vue           # 최상위 액자 컴포넌트
    │   └── main.js           # Vue 앱 시작점
    ├── package.json
    └── vite.config.js

---

## How To Run? (실행방법)

** Backend **

# 1. backend 폴더로 이동
cd backend

# 2. 필수 라이브러리 설치
pip install fastapi uvicorn firebase-admin

# 3. Firebase Admin SDK 키 설정
# Firebase 콘솔에서 발급받은 서비스 계정 키를 `firebase-key.json` 이름으로 backend 폴더 안에 넣습니다.

# 4. 서버 실행
uvicorn main:app --reload
# 백엔드 서버가 http://localhost:8000 에서 실행됩니다.

** Frontend **

# 1. 새 터미널을 열고 frontend 폴더로 이동
cd frontend

# 2. 필수 라이브러리 설치 (최초 1회)
npm install
npm install firebase vue-router

# 3. Firebase 환경설정
# `src/firebase.js` 파일 내의 `firebaseConfig` 객체에 본인의 Firebase 웹 키 값을 붙여넣습니다.

# 4. 개발 서버 실행
npm run dev
# 프론트엔드 서버가 http://localhost:5173 에서 실행됩니다.

