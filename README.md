# Checkine Project

Ai 프롬포트 기능을 도입해 근무자의 근무 패턴 분석 및, 주간 스크럼, 월간 리포트 작성 등 근태 관련에 대해서
고민하고 연구하고 있는 프로젝트입니다. 현재 개발 진행중이며 추가적인 기능은 하나씩 도입 중입니다.

## 기술 스택 (Tech Stack)

**Frontend**

- Framework: Vue 3 (Composition API)
- Styling: Tailwind CSS, Lucide-Vue-Next (Icons)
- Libraries: marked (Markdown 렌더링), html2pdf.js (보고서 추출)
- Firebase Authentication (구글 소셜 로그인)

**Backend**

- Framework: FastAPI (Python)
- Database: MySQL, SQLAlchemy (ORM)
- Authentication: Firebase Admin SDK, JWT 기반 Local Auth
- Integrations: Slack SDK, OpenAI API (또는 연동된 LLM)

## 주요 기능 (Features)

1. **구글 소셜 로그인 연동 (Firebase)**
   - Firebase Auth를 통해 구글 로그인
   - 프론트엔드에서 발급받은 ID Token을 FastAPI 백엔드에서 검증
2. **출퇴근 기록**
   - 출퇴근 시 이전 근무 기록(DB 내역)을 바탕으로 AI 프롬포트가 분석하여 데일리 근무 인사이트를 제공합니다.
   - 퇴근 기록 시에는 메모와 함꼐 그날 근무한 내용을 기입할 수 있습니다.(주간 근무 스크럼에 반영)
3. **주간 스크럼 자동 생성**
   - 일주일간의 출퇴근 기록와 메모를 취합하여 Markdown 형식으로 주간 스크럼 보고서를 자동 작성합니다.
4. **월간 근무 분석 리포트**
   - 근무 패턴 차트와 AI 종합 평가 리포트를 제공합니다.
   - 사용자는 월간 리포트를 분석된 내용을 바탕으로 근무 종합 내용을 판단할 수 있습니다.
   - PDF 파일로 추출하여 파일 형태로 저장하게 만들었습니다.
5. **Slack 연동**
   - 팀원들이 출퇴근 시, AI 인사이트와 함꼐 슬랙 채널로 실시간 전송하게 했습니다.
   - 현재는 임시 슬랙 토큰으로 연동해 놓은 상태이고 좀더 확장할 예정입니다.

## Architecture

```text
app/
├── routers/ # Controller 계층: HTTP 요청/응답 처리 및 라우팅 전담
├── services/ # Service 계층: AI 호출, 근무 시간 연산 등 핵심 비즈니스 로직 전담
├── crud/ # Repository 계층: SQLAlchemy를 통한 데이터베이스(CRUD) 접근 전담
├── schemas/ # DTO 계층: Pydantic을 활용한 도메인별 데이터 유효성 검증
├── models.py # 데이터베이스 테이블 스키마 정의
└── database.py # MySQL 세션 관리
- 3계층으로 나눈 이유 : API Router, DB 접근, Application 로직을 분리하여 코드 가독성과 용이성 확보, 에러 추적 활용에 도움이 될 수 있게 분리 했습니다.
- 보안 강화: 외부 API 토큰 및 Webhook URL 등 민감한 정보는 모두 .env를 통해 안전하게 관리됩니다.
```
## How To Run? (실행방법)

1. Environments 설정

```
# Database
DATABASE_URL="mysql+pymysql://user:password@localhost:3306/checkine"

# Slack Integration
SLACK_WEBHOOK_URL="[https://hooks.slack.com/services/](https://hooks.slack.com/services/)..."
SLACK_USER_TOKEN="xoxp-..."

# Firebase (firebase-key.json 파일 별도 필요)
GOOGLE_APPLICATION_CREDENTIALS="firebase-key.json"
```

2. Firebase Admin SDK 키 설정

Firebase 콘솔에서 발급받은 서비스 계정 키를 `firebase-key.json` 이름으로 backend 폴더 안에 넣습니다.

3. FastAPI 실행

```
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt

# 서버 실행 (uvicorn)
uvicorn app.main:app --reload
```

-> 백엔드 서버가 http://localhost:8000 에서 실행됩니다.

** Frontend **

1. 새 터미널을 열고 frontend 폴더로 이동

```
cd frontend
```

2. 필수 라이브러리 설치 (최초 1회)

```
npm install
```

3. Firebase 환경설정

`src/firebase.js` 파일 내의 `firebaseConfig` 객체에 본인의 Firebase 웹 키 값을 붙여넣습니다.

4. 개발 서버 실행

```
npm run dev
```

-> 프론트엔드 서버가 http://localhost:5173 에서 실행됩니다.


---

소규모 토이 프로젝트 개념으로 연구하고 만들어보고 싶어서 시작하게 된 근태 프로젝트 입니다.
저는 엣날에는 개발자가 되고 싶었지만 현재는 QA engineer로 일하여 자동화 스크립트 작업에 참여하기 시작해
코드 분석도 하고 체크리스트 자동화 작업도 수행하고 있습니다.

요즘에는 Ai와 함께할 수 있는 영역이 넓어지다 보니 사람이 수동적으로 수행하던 일들도
Ai가 쉽게 해결해주고 있는 세상입니다. 그렇다보니 문득 Ai가 우리 자리를 뺏어가면 어떡하지? 라는
두려움을 가지고 계신 분도 있다고 생각합니다.

저는 Ai와 공존하면서 기존의 시스템을 어떻게 더 발전시키냐에 따라 기존 기업의 시스템도 다양하게
발전할 수 있다고 믿고 있습니다. Ai가 요즘은 코드도 알아서 다 개발자의 의도에 맞춰서 작성해주다보니
그렇다면 Ai가 80%, 사람이 20% 정도로 손본다면 어떤 프로젝트가 나올지 궁금해지더군요. 그렇게 시작한 프로젝트가 Checkine Project 입니다.

현재 프로젝트는 끝난 게 아니라 여러가지 기능을 고민해보고 추가하면서 덧붙여 나가는 작업을 수행하고 있는 과정에 있습니다. 물론 현재는 로컬 환경에서만 구동하지만 앞으로 서비스 도입도 시도해보고 싶네요(기회가 된다면요 :> )

제 개인 첫 프로젝트인 만큼 앞으로 여러가지 작은 프로젝트를 만들어 나갈 예정입니다. 감사합니다.

/ QA 자동화 엔지니어의 꿈을 꾸면서 개발이 취미인 한 IT 종사자 편동혁.

---
