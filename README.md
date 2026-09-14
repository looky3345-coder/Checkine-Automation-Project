# Checkine — AI 기반 출퇴근 관리 시스템

> AI가 근무 패턴을 분석하고 Slack으로 리포트를 전송하는 B2B SaaS 근태 관리 서비스

**서비스 주소:** https://checkine.org

---

## 기술 스택

| 분류 | 기술 |
|------|------|
| **Frontend** | Vue 3, Vite, Tailwind CSS, Pinia, Leaflet |
| **Backend** | FastAPI, SQLAlchemy, PyMySQL |
| **Database** | MySQL 8.0 |
| **AI** | Groq (llama-3.1-8b-instant) |
| **인프라** | AWS EC2, Docker Compose, Cloudflare Tunnel, GitLab CI |
| **인증** | Google OAuth 2.0, Firebase, JWT |
| **연동** | Slack Webhook / SDK, Kakao Local API |

---

## 주요 기능

- **출퇴근 관리** — GPS 반경 검증, 출근/퇴근 기록, 실시간 근무 시간 타이머
- **AI 분석** — 출퇴근 패턴 분석, 월간 리포트 자동 생성, 주간 스크럼 리포트
- **Slack 연동** — 출퇴근 시 채널 알림, Deep Work(방해금지) 상태 수집
- **멀티테넌트** — 사업장(branch)별 데이터 격리 (Python ContextVar 기반)
- **관리자 기능** — 직원 관리, 사업장 위치 설정, 초대 코드 발급
- **캘린더/통계** — 월별 근태 현황, 통계 대시보드

---

## 아키텍처

```
[Mobile/Web Browser]
        │
        ▼
[Cloudflare Tunnel] → checkine.org
        │
        ├─ Frontend (Vue3, nginx, :5173)
        │
        └─ Backend (FastAPI, uvicorn, :8000)
                │
                ├─ TenantMiddleware (JWT → branch_id ContextVar 주입)
                ├─ Multi-tenant ORM Filter (SQLAlchemy event)
                └─ MySQL 8.0 (:3306)
```

---

## 로컬 실행

```bash
# 환경변수 설정 (.env)
DB_PASSWORD=...
KAKAO_API_KEY=...
SLACK_WEBHOOK_URL=...
SLACK_USER_TOKEN=...
GROQ_API_KEY=...
SECRET_KEY=...

# 실행
docker compose up -d
```

---

## 개발 히스토리

### Phase 1 — 프로젝트 초기 구성
- 프로젝트 디렉토리 구조 설계, FastAPI + Vue3 초기 뼈대
- Google OAuth 2.0 로그인 연동 (Firebase)
- 메인 페이지 UI 구성, 로고 적용

### Phase 2 — 핵심 기능 구현
- MySQL 기반 출퇴근 시스템 구현 (출근/퇴근 버튼, 상태 관리)
- AI 분석 도입 — Gemini 기반 출퇴근 패턴 분석 메시지
- 통계 대시보드, 캘린더 메뉴 구현
- Slack Webhook 연동 — 출퇴근 시 채널 알림
- Slack SDK 연동 — Deep Work(방해금지) 상태 수집 및 AI 분석 반영
- 월간 리포트 PDF 저장 기능
- 다크모드 전체 적용

### Phase 3 — 인프라 및 보안
- AWS EC2 배포, Docker Compose 구성
- Cloudflare Tunnel 적용 (HTTPS, 도메인 연결)
- JWT 인증 도입 — 모든 API 요청 토큰 기반 인가
- B2B 멀티테넌트 구조 설계 — 사업장(branch)별 데이터 격리
  - Python `ContextVar`로 `branch_id` 전파
  - SQLAlchemy ORM 이벤트로 자동 필터 주입
- 하드코딩된 API 키 → 환경변수 분리
- 프로필 이미지 Docker 볼륨 영구 마운트

### Phase 4 — AI 엔진 고도화 및 UX 개선
- AI 엔진 Gemini → **Groq (llama-3.3-70b)** 전환 (속도/비용 개선)
- Groq 재시도 로직 전체 적용
- GPS 기반 출퇴근 반경 검증 기능 추가 (Haversine 공식)
  - 멀티테넌트 ContextVar 임포트 경로 이슈 디버깅 및 수정
    (`app.core.tenant` vs `core.tenant` 모듈 이중화 문제 해결)
- 사업장 위치 설정 UI — Leaflet + OpenStreetMap 지도 기반
- 주소 검색 — Nominatim → **Kakao Local API** 교체 (한국 도로명 번길 지원)
- 직원 부서/직급/권한 편집 기능
- 모바일 반응형 전면 개선
- 페이지 제목 영문 → 한글 통일

### Phase 5 — 안정화 및 버그 수정
- MySQL stale connection 간헐적 500 오류 수정 (`pool_pre_ping`, `pool_recycle`)
- 한글 인코딩 깨짐 수정 (`charset=utf8mb4` 명시)
- 출퇴근 메시지 컬럼 `VARCHAR(255)` → `TEXT` 변경 (AI 장문 메시지 대응)
- 주소 검색 드롭다운 z-index 수정 (Leaflet 지도 위로 노출)
- `alert()` → 토스트 알림 컴포넌트 통일
- Vite 프로덕션 빌드 전환 (nginx 서빙)

### Phase 6 — 보안 강화 및 성능 최적화
- `/api/admin/users/today` 인증 누락 패치 (`require_admin` 추가)
- 미퇴근 상태 자동 처리 — 출근 시 전날 미완료 기록 23:59:59 자동 종료
- `attendances` 테이블 중복 출근 방지 UNIQUE 제약 추가 `(user_id, branch_id, date)`
- 프로필 이미지 업로드 보안 강화
  - 허용 확장자 화이트리스트 (jpg/jpeg/png/gif/webp)
  - 매직 바이트 기반 실제 파일 타입 검증 (확장자 위조 방지)
  - 파일 크기 5MB 제한
- N+1 쿼리 제거 — 직원별 반복 쿼리 → 단일 쿼리 + map 처리
- AI 분석 백그라운드 처리 — 출퇴근 버튼 즉시 응답, AI/Slack은 비동기 처리

### Phase 7 — 인증 보안 강화
- JWT Refresh Token 도입
  - Access Token 만료: 24시간 → **1시간** 단축
  - Refresh Token: 7일 만료, 재발급 시 rotation (새 refresh token 함께 발급)
  - `token type` 필드로 access/refresh 혼용 공격 차단 (미들웨어 레벨)
  - `/api/auth/refresh` 엔드포인트 추가
  - Frontend axios 인터셉터 — 401 수신 시 자동 토큰 갱신 후 원래 요청 재시도
  - 동시 다발 401 시 pending queue로 중복 갱신 방지

### Phase 8 — UX 개선 및 AI 메시지 품질 개선
- AI 출퇴근 메시지 자동 표시
  - BackgroundTask로 생성되는 AI 메시지를 polling으로 수신 (3초 간격, 최대 45초)
  - 출근/퇴근 직후 메시지 생성 완료 시 자동으로 화면에 표시
- 캘린더 UX 개선
  - 월 이동 시 `selectedDate` 범위 초과 버그 수정 (현재 월 → 오늘, 다른 월 → 1일)
  - 주말 색상 구분 — 일요일 빨간색, 토요일 파란색 (헤더 + 날짜 셀)
  - 업무 중(`WORKING`) 상태 "업무 중" 배지 추가 (녹색 pulse 애니메이션)
  - 퇴근 완료(`DONE`) 기록에 총 근무 시간 카드 표시
- Analytics 버그 수정
  - `downloadPDF` 함수 미정의 오류 수정
  - `alert()` 3개 → 토스트 알림 교체
  - 통계 데이터 로드 실패 시 toast 알림 추가
- AI 메시지 품질 개선
  - AI 모델 `llama-3.3-70b-versatile` → `llama-3.1-8b-instant` 교체 (지시 이탈 최소화)
  - System role 한국어 전용 지시 추가 (러시아어·한자 혼용 방지)
  - Few-shot 예시 기반 프롬프트로 전환 (따옴표·1인칭 표현 금지)
  - 출근 시각 이상값(120분 초과) 클램핑 처리
  - `max_tokens` 제한으로 메시지 길이 강제 제어

### Phase 9 — 지각/조퇴 자동 감지 및 통계

- 사업장별 근무 시간 설정 (`work_start_time` / `work_end_time`, 기본 09:00~18:00)
- 출근 시 기준 시간 초과 → `is_late` 자동 감지
- 퇴근 시 기준 시간 이전 → `is_early_leave` 자동 감지
- 관리자 페이지에서 근무 시간 설정 UI 추가 (`PATCH /api/admin/branch/schedule`)
- 캘린더: 날짜 셀에 지각(빨간 점) / 조퇴(주황 점) 표시, 상세 패널에 지각/조퇴 배지 추가
- 통계 페이지: 이달 지각/조퇴 횟수 카드 추가

---

### Phase 10 — 관리자 출퇴근 기록 수정/보정

- `PATCH /api/admin/attendance/{id}` 엔드포인트 추가
- 관리자가 직원의 출근/퇴근 시간 직접 수정 가능
- 수정 시 `work_seconds` 자동 재계산, 상태(WORKING/DONE) 자동 갱신
- 지각/조퇴 플래그 수동 토글 지원
- 직원 관리 페이지에 수정 버튼 및 모달 UI 추가

---

### Phase 11 — GitLab CI 파이프라인 및 Notion 자동 동기화

- GitLab CI/CD 파이프라인 구성 (`.gitlab-ci.yml`)
  - `frontend-build` — Node 20 환경에서 `npm ci && npm run build` 빌드 검증
  - `docker-validate` — `docker compose config`로 Compose 설정 유효성 검사
  - `notion-sync` — 빌드 성공 후 README.md를 Notion 페이지에 자동 동기화
- Notion 동기화 스크립트 (`.gitlab/scripts/notion_sync.py`)
  - Markdown → Notion 블록 변환 (헤딩, 목록, 코드 블록, 체크리스트, 구분선)
  - 기존 페이지 내용 전체 삭제 후 재업로드 (100개 블록 단위 청크)
  - `NOTION_TOKEN`, `NOTION_PAGE_ID` GitLab CI/CD Variables로 관리

---

### Phase 12 — 모바일 웹 UX 개선

- 사이드바 초기값 수정 — 모바일(`< 768px`)에서 기본값 closed로 변경 (기존: 오버레이 열린 채 시작)
- iOS 자동 줌 방지 — 퇴근 메모 textarea `font-size` 16px 고정 (16px 미만 시 iOS 자동 줌 발생)
- Toast 알림 safe-area 대응 — `env(safe-area-inset-bottom)` 적용으로 홈 인디케이터 / 내비바 가림 방지
- 직원 관리 테이블 스크롤 힌트 — 모바일에서 "← 좌우로 스크롤하세요" 안내 문구 추가

---

### Phase 13 — 로그인 페이지 보완 및 비밀번호 찾기 기능

- 로그인 input 전체 `font-size: 16px` 고정 (iOS 자동 줌 방지)
- Google 로그인 세션 `browserSessionPersistence` → `browserLocalPersistence` 교체 (탭 닫아도 로그인 유지)
- 이메일 회원가입 후 자동 로그인 처리 (환영 모달 닫으면 바로 서비스 진입)
- 에러 메시지 수동 닫기(X) 버튼 추가
- 비밀번호 찾기 기능 구현 (Gmail SMTP + 30분 만료 토큰)
  - `POST /api/auth/forgot-password` — 이메일로 재설정 링크 발송
  - `POST /api/auth/reset-password` — 토큰 검증 + 비밀번호 변경
  - `/reset-password` 전용 페이지 추가

---

### Phase 14 — 휴가·반차 신청 및 승인 시스템

- 휴가 신청·승인 전체 흐름 구현 (직원 신청 → 관리자 승인/반려)
- 휴가 유형: 연차 / 오전반차 / 오후반차 / 병가
- 반차 신청 시 종료일 입력 자동 숨김 (날짜 혼동 방지)
- 과거 날짜 신청 불가 (`min=오늘` 입력 제한)
- 인라인 취소 확인 UI 적용 (브라우저 `confirm()` 제거)
- 날짜 한국어 포맷 표시 (`2026년 7월 11일`)
- 관리자 탭: 전체 신청 목록 테이블 + 승인/반려 모달 + 코멘트
- 캘린더 페이지에 승인된 휴가 녹색 점 표시
- Backend: `LeaveRequest` 모델, 중복 신청 방지 로직 (`leave_service.py`)
- API: `POST /api/leave/request`, `GET /api/leave/my`, `GET /api/leave/my/approved`, `DELETE /api/leave/{id}`, `PATCH /api/leave/admin/{id}/approve|reject`

---

### Phase 15 — 연차 잔여 관리 및 근태 엑셀 내보내기

- **연차 잔여 관리**
  - `LeaveBalance` 모델 추가 — 직원별 연도별 연차 총량 관리
  - 근로기준법 제60조 기준 연차 자동 계산 (1년 미만: 월 1일 / 1년↑: 15일 / 3년↑: 2년마다 1일 추가, 최대 25일)
  - 토·일 제외 영업일 계산 — 금~월 신청 시 실제 차감일 2일로 처리
  - 반차 0.5일 차감, 병가 차감 없음
  - 신청 시 잔여 연차 부족 검증 + 승인 시 재검증
  - 신청 모달에 차감 예정 일수 및 잔여 → 신청 후 잔여 미리보기 표시
  - 관리자 연차 관리 탭 — 직원별 총/사용/잔여 조회 및 수동 수정
  - `User.hire_date`(입사일) 추가 — 사업장 관리 직원 편집 모달에서 설정
  - API: `GET /api/leave/my/balance`, `GET /api/leave/calc-days`, `GET /api/leave/admin/balances`, `PATCH /api/leave/admin/balance/{user_id}`

- **근태 데이터 엑셀 내보내기**
  - 관리자 전용 — 연·월 선택 후 `.xlsx` 다운로드
  - 항목: 이름 / 부서 / 직위 / 날짜 / 출근·퇴근 시간 / 근무시간 / 지각 / 조퇴 / 상태 / 메모
  - 헤더 스타일링, 교번 행 색상, 자동 필터, 1행 틀 고정 적용
  - API: `GET /api/admin/export/attendance?year=&month=`

### Phase 16 — pytest API 테스트

- **테스트 인프라 구성**
  - `pytest.ini`: `pythonpath = . app` 으로 Docker PYTHONPATH 환경 미러링
  - `conftest.py`: SQLite StaticPool 인메모리 DB, Firebase mock, `get_db` 오버라이드, JWT 픽스처
  - `tests/__init__.py` 미사용 — `/app/__init__.py` 존재 시 pytest가 패키지 루트를 `/`로 올라가는 버그 방지
- **단위 테스트** (`test_leave_unit.py`) — HTTP/DB 없이 순수 함수 검증
  - `calc_business_days`: 주말, 공휴일(광복절·추석·신정), 월 경계 케이스 9개
  - `calc_entitlement`: 1개월 미만·6개월·11개월 상한·1년·2년·3년·5년·25년·30년 10개
- **인증 API 테스트** (`test_auth.py`) 10개
  - 로컬 로그인 성공/비밀번호 오류/미가입 이메일/관리자 role 반환
  - 토큰 갱신 성공/access token으로 refresh 시도 거부/잘못된 토큰 거부
  - 미들웨어 인증 — 무토큰 401 / 잘못된 토큰 401 / 유효 토큰 통과
- **휴가 API 통합 테스트** (`test_leave_api.py`) 19개
  - 영업일 계산 미리보기 (평일·반차·주말)
  - 잔여 연차 조회 (총/사용/잔여 일치 검증)
  - 연차·반차·병가 신청 성공, 주말 신청 400, 종료일 역순 400
  - 내 신청 목록 / 승인된 목록 조회
  - 관리자 전체 조회 / 직원 권한으로 403 / 승인·반려 처리 / 이중 처리 방지
  - 연차 수동 조정, 잔여 일괄 조회, 신청 취소 / 미존재 건 404
- **실행 방법**: `docker compose exec backend python -m pytest tests/ -v`
- **최종 결과**: 49/49 PASSED

### Phase 17 — 로컬(비-Docker) pytest 커버리지 환경 및 AI 테스트케이스 생성 파이프라인 착수

- **로컬 venv 테스트 환경**: Docker 없는 머신에서도 `backend/.venv`에 `requirements.txt` + `pytest-cov`를 설치해 `pytest --cov=app --cov-branch --cov-report=json:coverage.json` 실행 가능하도록 구성
- **버그 수정**: `conftest.py`가 `SECRET_KEY`/`DB_PASSWORD`는 더미로 세팅하면서 `GROQ_API_KEY`는 빠뜨려, `app.main` 임포트 시 `ai_service.py`의 모듈 레벨 `Groq(api_key=...)` 초기화가 `GroqError`로 실패하던 문제 수정 (`os.environ.setdefault("GROQ_API_KEY", ...)` 추가)
- **`backend/.gitignore` 추가**: `.venv/`, `.coverage`, `coverage.json`, `htmlcov/` 제외
- **AI 테스트케이스 생성 파이프라인 착수** — 커버리지 갭을 타겟팅해 `claude -p` / `codex -p` 양쪽에 ISTQB 기법(경계값 분석, 동등분할) 기반 테스트 케이스를 요청하는 도구. 이 저장소와는 완전히 분리된 독립 프로젝트로 개발 중 (`Desktop/ai-testgen`, 별도 git repo). 1단계(coverage.json → 미커버 갭 추출, ast 기반 함수/스니펫 매핑)와 2단계(ISTQB 프롬프트 생성 + 듀얼 LLM 서브프로세스 호출)까지 구현·검증 완료. 실제 backend coverage.json(전체 커버리지 50%)에 대해 339개 갭 추출 확인. 3~5단계(교차검증/CSV 변환·pytest 실행/실패 로그 피드백 루프)는 미구현

---

## 향후 계획

| 순서 | 항목 | 내용 |
|------|------|------|
| 1 | **DB 마이그레이션 관리** | Alembic 도입 — 컬럼 추가 시 수동 ALTER 불필요 |
| 2 | **PWA 적용** | 오프라인 지원, 홈 화면 추가, 푸시 알림 |
