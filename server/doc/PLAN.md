# CoursePick - FastAPI 개발 계획서

**작성일:** 2025-09-20  
**프로젝트:** 자동차/오토바이 기반 주말 드라이브 코스 + 카페/맛집 큐레이션 서비스  
**기술스택:** FastAPI (async), PostgreSQL, Alembic, SQLAlchemy, Redis, Kubernetes

---

## 📋 프로젝트 개요

### 목표
- 30-50대 타겟 사용자를 위한 주말 드라이브 코스 추천 서비스
- 날씨/교통 정보를 반영한 실시간 추천 시스템
- 코스별 카페/맛집 POI 정보 제공
- 사용자 북마크 및 히스토리 관리

### 핵심 기능
- 위치 기반 코스 추천 (자동차/오토바이 구분)
- 날씨/교통 조건 반영 점수 시스템
- 시즌별 태그 매칭 (벚꽃/단풍/야경 등)
- 코스별 경유지 POI 정보
- 사용자 즐겨찾기 및 방문 히스토리

---

## 🚀 개발 단계별 계획

### Phase 1: 프로젝트 부트스트랩 (1주)

#### 1.1 프로젝트 구조 설정
- [ ] FastAPI 프로젝트 초기 구조 생성
- [ ] 가상환경 설정 및 의존성 통합 관리
  - `requirements-common.txt` (공통 의존성)
  - `requirements-dev.txt` (개발 전용: uvicorn, pytest, black 등)
  - `requirements-prod.txt` (운영 전용: gunicorn, 모니터링 도구 등)
  - `requirements.txt` (전체 통합 파일)
- [ ] 디렉터리 구조 구성

```
app/
├── main.py                 # FastAPI 애플리케이션 진입점
├── core/
│   ├── config.py          # 환경설정 관리
│   ├── logging.py         # 로깅 설정
│   └── security.py        # 인증/보안 설정
├── api/
│   └── v1/
│       ├── __init__.py
│       ├── routes_courses.py
│       ├── routes_pois.py
│       ├── routes_bookmarks.py
│       └── routes_histories.py
├── db/
│   ├── models/            # SQLAlchemy 모델
│   ├── migrations/        # Alembic 마이그레이션
│   └── database.py        # DB 연결 설정
├── services/
│   ├── recommendation.py  # 추천 서비스
│   ├── weather_ingest.py  # 날씨 데이터 수집
│   └── traffic_ingest.py  # 교통 데이터 수집
├── schemas/               # Pydantic 스키마
├── tests/                 # 테스트 코드
│   ├── conftest.py        # pytest 설정 및 픽스처
│   ├── test_data/         # 테스트용 더미 데이터
│   └── utils/             # 테스트 유틸리티
└── utils/                 # 유틸리티 함수
```

#### 1.2 기본 환경 구성
- [ ] 환경변수 관리 (.env, config.py)
  - `.env.common` (공통 설정)
  - `.env.dev` (개발 환경)
  - `.env.prod` (운영 환경)
  - 컨테이너 빌드 후 환경별 배포 고려
- [ ] 로깅 시스템 구성 (JSON 구조화)
  - 개발환경: 폭넓은 로그 수집 (디버깅용)
  - 운영환경: Access Log 중심 (fluent-bit → Loki)
  - 구조화된 JSON 포맷으로 로그 출력
- [ ] Docker 컨테이너 설정 (개발/배포용)
- [ ] pytest 테스트 환경 구성
  - 모든 기능에 대한 테스트 작성 필수
  - 데이터베이스 테스트: SQLite 인메모리 DB 사용
  - 테스트용 더미 데이터 자동 생성 로직 구현
- [ ] 기본 헬스체크 엔드포인트 구현

#### 1.3 데이터베이스 초기 설정
- [ ] PostgreSQL 연결 설정
- [ ] Alembic 초기화 및 설정
- [ ] 비동기 데이터베이스 세션 관리 구현

---

### Phase 2: 데이터 모델 및 스키마 정의 (1주)

#### 2.1 SQLAlchemy 모델 정의
- [ ] **courses** 모델 (드라이브/바이크 코스)
  - id, name, description, polyline, distance_km, duration_min
  - vehicle_type (CAR/BIKE), difficulty_level, scenic_score, safety_score
  - season_tags, created_at, updated_at
- [ ] **pois** 모델 (관심지점)
  - id, name, category (CAFE/RESTAURANT/GAS_STATION/REPAIR_SHOP)
  - lat, lng, address, phone, rating, created_at
- [ ] **course_pois** 모델 (코스-POI 연결)
  - course_id, poi_id, distance_from_start_km, order_index
- [ ] **weather_snapshots** 모델
  - id, lat, lng, temperature, weather_condition, wind_speed, timestamp
- [ ] **traffic_snapshots** 모델
  - id, road_segment, traffic_level, average_speed, timestamp
- [ ] **users** 모델 (사용자 정보)
  - id, device_id, preferences, created_at
- [ ] **bookmarks** 모델 (즐겨찾기)
  - id, user_id, course_id, created_at
- [ ] **histories** 모델 (방문 히스토리)
  - id, user_id, course_id, status (PLANNED/IN_PROGRESS/COMPLETED), visited_at

#### 2.2 Pydantic 스키마 정의
- [ ] 요청/응답 스키마 정의
- [ ] 데이터 검증 규칙 설정
- [ ] API 문서화를 위한 예시 데이터 추가

#### 2.3 데이터베이스 마이그레이션
- [ ] 초기 마이그레이션 파일 생성
- [ ] 인덱스 및 제약조건 설정
- [ ] 지리적 데이터 처리를 위한 설정 (PostGIS 고려)

---

### Phase 3: 기본 CRUD 및 데이터 수집 (1.5주)

#### 3.1 코스/POI CRUD 구현
- [ ] 코스 데이터 CRUD API
  - 코스 생성, 조회, 수정, 삭제
  - 위치 기반 코스 검색
  - 차량 타입별 필터링
- [ ] POI 데이터 CRUD API
  - POI 생성, 조회, 수정, 삭제
  - 카테고리별 검색
  - 반경 내 POI 검색

#### 3.2 외부 데이터 수집 시스템
- [ ] 날씨 API 연동 (OpenWeatherMap)
  - API 키 관리 및 보안
  - 데이터 수집 스케줄링
  - 에러 핸들링 및 재시도 로직
- [ ] 교통 정보 API 연동 (Google Maps Traffic)
  - 실시간 교통 정보 수집
  - 도로 구간별 데이터 저장
- [ ] 백그라운드 태스크 구현 (APScheduler)
  - 주기적 데이터 수집 작업
  - 크론잡 스케줄링

#### 3.3 데이터 검증 및 저장
- [ ] 수집된 데이터 유효성 검증
- [ ] 중복 데이터 처리
- [ ] 데이터 정규화 및 저장

---

### Phase 4: 추천 시스템 및 캐시 구현 (2주)

#### 4.1 추천 알고리즘 구현
- [ ] 점수 계산 로직 구현
```python
final_score = (w1 * weather_score + 
               w2 * traffic_score +
               w3 * scenic_score + 
               w4 * safety_score +
               w5 * distance_fit + 
               w6 * season_fit)
```
- [ ] 가중치 설정 (차량 타입별 차별화)
- [ ] 사용자 위치 기반 필터링
- [ ] 시즌별 태그 매칭 로직

#### 4.2 Redis 캐시 시스템
- [ ] Redis 연결 및 설정
- [ ] 추천 결과 캐시 전략
  - 캐시 키 설계 (위치, 차량타입, 시간 기반)
  - TTL 설정 (30분)
- [ ] 캐시 무효화 전략
  - 날씨/교통 데이터 업데이트 시
  - 코스 정보 변경 시

#### 4.3 성능 최적화
- [ ] 데이터베이스 쿼리 최적화
- [ ] 비동기 처리 구현
- [ ] 응답 시간 모니터링 (목표: p95 < 300ms)

---

### Phase 5: API 엔드포인트 구현 (1.5주)

#### API 설계 원칙
- **버전 관리**: 모든 API는 `/v1/` prefix 사용
- **RESTful 설계**: 리소스 기반 URL 구조
- **일관된 응답 형식**: JSON 기반 표준화된 응답 구조
- **에러 처리**: HTTP 상태 코드와 일관된 에러 메시지

#### 5.1 핵심 API 구현
- [ ] `GET /v1/health` - 헬스체크
- [ ] `GET /v1/courses/recommendations` - 추천 코스
  - 파라미터: lat, lng, vehicle_type, desired_time_min, max_results
  - 응답: 추천 코스 목록 + 점수 + 기본 POI 정보
- [ ] `GET /v1/courses/{course_id}` - 코스 상세 정보
- [ ] `GET /v1/courses/{course_id}/pois` - 코스 경유지 POI

#### 5.2 POI 및 검색 API
- [ ] `GET /v1/pois` - POI 검색
  - 파라미터: q(검색어), category, lat, lng, radius_m
  - 응답: 필터링된 POI 목록

#### 5.3 사용자 기능 API
- [ ] `POST /v1/bookmarks` - 북마크 추가
- [ ] `GET /v1/bookmarks` - 북마크 목록 조회
- [ ] `DELETE /v1/bookmarks/{id}` - 북마크 삭제
- [ ] `POST /v1/histories` - 히스토리 추가
- [ ] `GET /v1/histories` - 히스토리 조회 (상태별 필터)

#### 5.4 인증 및 보안
- [ ] JWT 토큰 기반 인증 (선택적)
- [ ] 디바이스 ID 기반 익명 사용자 지원
- [ ] API 키 인증 (관리자 기능)
- [ ] 요청 제한 (Rate Limiting)

---

### Phase 6: 테스트 및 품질 보증 (1주)

#### 6.1 단위 테스트
- [ ] 추천 알고리즘 테스트
- [ ] 데이터 모델 테스트
- [ ] 서비스 로직 테스트

#### 6.2 통합 테스트
- [ ] API 엔드포인트 테스트
- [ ] 데이터베이스 연동 테스트
- [ ] 캐시 동작 테스트

#### 6.3 성능 테스트
- [ ] 추천 API 응답 시간 검증
- [ ] 동시 요청 처리 테스트
- [ ] 메모리 사용량 모니터링

#### 6.4 보안 테스트
- [ ] SQL 인젝션 방지 검증
- [ ] 인증/인가 테스트
- [ ] 민감 정보 노출 검사

---

### Phase 7: 배포 및 운영 환경 구성 (1주)

#### 7.1 컨테이너화
- [ ] Docker 이미지 최적화 (멀티스테이지 빌드)
- [ ] 환경별 설정 분리 (dev/staging/prod)

#### 7.2 Kubernetes 배포
- [ ] Deployment 매니페스트 작성
- [ ] Service 및 Ingress 설정
- [ ] ConfigMap 및 Secret 관리
- [ ] HPA (Horizontal Pod Autoscaler) 설정

#### 7.3 모니터링 및 로깅
- [ ] Prometheus metrics 엔드포인트 구현
- [ ] 구조화된 JSON 로깅
- [ ] Liveness/Readiness Probe 설정
- [ ] 알림 설정 (Slack/이메일)

#### 7.4 CI/CD 파이프라인
- [ ] GitHub Actions 워크플로우 구성
- [ ] 자동 테스트 실행
- [ ] 이미지 빌드 및 배포 자동화

---

## 🔒 보안 및 민감 정보 관리

### 환경변수 관리
- [ ] 데이터베이스 연결 정보 (DATABASE_URL)
- [ ] 외부 API 키 (WEATHER_API_KEY, TRAFFIC_API_KEY)
- [ ] JWT 시크릿 키 (JWT_SECRET)
- [ ] Redis 연결 정보 (REDIS_URL)

### .gitignore 설정
```
# 환경변수 파일
.env
.env.common
.env.dev
.env.prod
.env.local
.env.production

# 로그 파일
*.log
logs/

# Python 캐시
__pycache__/
*.pyc
*.pyo
*.pyd

# 테스트 관련
.pytest_cache/
.coverage
htmlcov/
.tox/

# IDE 설정
.vscode/
.idea/
*.swp
*.swo

# 데이터베이스
*.db
*.sqlite3

# 임시 파일
.DS_Store
Thumbs.db
```

---

## 📊 성능 목표

- **추천 API 응답시간**: p95 < 300ms
- **동시 사용자**: 1000명 이상 지원
- **가용성**: 99.9% 이상
- **캐시 적중률**: 80% 이상

---

## 🛠 개발 도구 및 라이브러리

### 의존성 관리 구조
- **requirements-common.txt**: 공통 의존성
```
fastapi==0.104.1
sqlalchemy[asyncio]==2.0.23
asyncpg==0.29.0
alembic==1.12.1
redis==5.0.1
pydantic==2.5.0
```

- **requirements-dev.txt**: 개발 환경 전용
```
uvicorn[standard]==0.24.0  # 개발 서버
pytest==7.4.3
pytest-asyncio==0.21.1
black==23.9.1
isort==5.12.0
mypy==1.6.1
```

- **requirements-prod.txt**: 운영 환경 전용
```
gunicorn==21.2.0  # 운영 서버
prometheus-client==0.18.0
```

### 서버 실행 방식
- **개발환경**: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- **운영환경**: `gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000`

### 개발 도구
- **IDE**: VS Code / PyCharm
- **API 테스트**: Postman / HTTPie
- **데이터베이스 관리**: pgAdmin / DBeaver
- **모니터링**: Grafana + Prometheus

---

## 📅 일정 요약

| Phase | 기간 | 주요 작업 |
|-------|------|-----------|
| Phase 1 | 1주 | 프로젝트 부트스트랩 |
| Phase 2 | 1주 | 데이터 모델 정의 |
| Phase 3 | 1.5주 | CRUD 및 데이터 수집 |
| Phase 4 | 2주 | 추천 시스템 구현 |
| Phase 5 | 1.5주 | API 엔드포인트 |
| Phase 6 | 1주 | 테스트 및 QA |
| Phase 7 | 1주 | 배포 환경 구성 |

**총 개발 기간**: 약 8주

---

## ✅ 개발자 체크리스트

### Phase 1 완료 체크리스트
- [ ] 의존성 파일 생성 및 설치 확인
  - `requirements-common.txt`, `requirements-dev.txt`, `requirements-prod.txt`
  - `requirements.txt` (통합 파일)
- [ ] `app/main.py` 파일 생성 및 FastAPI 앱 실행 확인
- [ ] `app/core/config.py` 환경설정 클래스 구현
- [ ] `app/core/logging.py` 로깅 설정 구현 (환경별 로그 레벨 분리)
- [ ] 환경변수 파일 생성 (`.env.common`, `.env.dev`, `.env.prod`)
- [ ] `.gitignore` 파일 업데이트 (모든 환경변수 파일 포함)
- [ ] `GET /v1/health` 엔드포인트 구현 및 테스트 (v1 API 라우팅 적용)
- [ ] Docker 컨테이너 빌드 및 실행 확인 (환경별 설정 적용)
- [ ] `tests/conftest.py` pytest 설정 및 픽스처 구현
- [ ] SQLite 인메모리 DB를 사용한 테스트 환경 구성
- [ ] 테스트용 더미 데이터 생성 로직 구현 (`tests/test_data/`)
- [ ] PostgreSQL 연결 테스트 성공
- [ ] Alembic 초기화 완료 (`alembic init` 실행)

### Phase 2 완료 체크리스트
- [ ] `app/db/models/` 디렉터리에 모든 모델 파일 생성
- [ ] `courses.py` 모델 정의 및 필드 검증
- [ ] `pois.py` 모델 정의 및 관계 설정
- [ ] `users.py`, `bookmarks.py`, `histories.py` 모델 구현
- [ ] `weather_snapshots.py`, `traffic_snapshots.py` 모델 구현
- [ ] `app/schemas/` 디렉터리에 Pydantic 스키마 정의
- [ ] 초기 마이그레이션 파일 생성 (`alembic revision --autogenerate`)
- [ ] 마이그레이션 적용 테스트 (`alembic upgrade head`)
- [ ] 데이터베이스 테이블 생성 확인
- [ ] 모델 간 관계 설정 검증

### Phase 3 완료 체크리스트
- [ ] `app/api/v1/routes_courses.py` CRUD 엔드포인트 구현
- [ ] `app/api/v1/routes_pois.py` CRUD 엔드포인트 구현
- [ ] 코스 생성/조회/수정/삭제 API 테스트
- [ ] POI 생성/조회/수정/삭제 API 테스트
- [ ] 위치 기반 검색 기능 구현 및 테스트
- [ ] `app/services/weather_ingest.py` 날씨 API 연동 구현
- [ ] `app/services/traffic_ingest.py` 교통 API 연동 구현
- [ ] 외부 API 키 환경변수 설정 및 테스트
- [ ] APScheduler 설정 및 크론잡 테스트
- [ ] 데이터 수집 로직 단위 테스트 작성

### Phase 4 완료 체크리스트
- [ ] `app/services/recommendation.py` 추천 서비스 구현
- [ ] 점수 계산 알고리즘 구현 및 단위 테스트
- [ ] 차량 타입별 가중치 설정 구현
- [ ] 시즌별 태그 매칭 로직 구현
- [ ] Redis 연결 설정 및 테스트
- [ ] 캐시 키 설계 및 TTL 설정 구현
- [ ] 캐시 적중/미스 로직 테스트
- [ ] 추천 API 응답 시간 300ms 이하 달성
- [ ] 데이터베이스 쿼리 최적화 완료
- [ ] 비동기 처리 구현 및 검증

### Phase 5 완료 체크리스트
- [ ] `GET /v1/courses/recommendations` API 구현 및 테스트
- [ ] `GET /v1/courses/{course_id}` API 구현 및 테스트
- [ ] `GET /v1/courses/{course_id}/pois` API 구현 및 테스트
- [ ] `GET /v1/pois` 검색 API 구현 및 테스트
- [ ] `POST /v1/bookmarks` API 구현 및 테스트
- [ ] `GET /v1/bookmarks` API 구현 및 테스트
- [ ] `DELETE /v1/bookmarks/{id}` API 구현 및 테스트
- [ ] `POST /v1/histories` API 구현 및 테스트
- [ ] `GET /v1/histories` API 구현 및 테스트
- [ ] JWT 인증 미들웨어 구현 (선택적)
- [ ] API 키 인증 구현 (관리자용)
- [ ] Rate Limiting 구현 및 테스트
- [ ] 모든 API 엔드포인트 Swagger 문서 확인

### Phase 6 완료 체크리스트
- [ ] 추천 알고리즘 단위 테스트 작성 (커버리지 90% 이상)
- [ ] 데이터 모델 단위 테스트 작성
- [ ] 서비스 로직 단위 테스트 작성
- [ ] API 엔드포인트 통합 테스트 작성
- [ ] 데이터베이스 연동 테스트 작성
- [ ] Redis 캐시 동작 테스트 작성
- [ ] 추천 API 성능 테스트 (p95 < 300ms 검증)
- [ ] 동시 요청 처리 테스트 (1000명 동시 사용자)
- [ ] 메모리 사용량 모니터링 및 최적화
- [ ] SQL 인젝션 방지 테스트
- [ ] 인증/인가 보안 테스트
- [ ] 전체 테스트 커버리지 80% 이상 달성

### Phase 7 완료 체크리스트
- [ ] `Dockerfile` 멀티스테이지 빌드 구현
- [ ] Docker 이미지 빌드 및 실행 테스트
- [ ] `k8s/deployment.yaml` 매니페스트 작성
- [ ] `k8s/service.yaml` 매니페스트 작성
- [ ] `k8s/configmap.yaml` 환경설정 매니페스트 작성
- [ ] `k8s/secret.yaml` 시크릿 매니페스트 작성
- [ ] HPA 설정 및 스케일링 테스트
- [ ] Liveness Probe 설정 및 테스트
- [ ] Readiness Probe 설정 및 테스트
- [ ] `/metrics` Prometheus 엔드포인트 구현
- [ ] 구조화된 JSON 로깅 구현
- [ ] GitHub Actions 워크플로우 작성
- [ ] CI/CD 파이프라인 테스트 실행

### 코드 품질 체크리스트
- [ ] 모든 함수에 타입 힌트 적용
- [ ] 모든 복잡한 로직에 한글 주석 추가
- [ ] 코드 포매팅 (black, isort) 적용
- [ ] 린팅 (flake8, mypy) 통과
- [ ] 보안 스캔 (bandit) 통과
- [ ] 의존성 취약점 검사 (safety) 통과

### 문서화 체크리스트
- [ ] API 문서 (Swagger/OpenAPI) 완성
- [ ] README.md 작성 (설치, 실행, 테스트 방법)
- [ ] 환경 설정 가이드 작성
- [ ] 배포 가이드 작성
- [ ] 트러블슈팅 가이드 작성
- [ ] 코드 주석 및 docstring 작성

### 운영 준비 체크리스트
- [ ] 환경변수 설정 완료 (`.env.common`, `.env.dev`, `.env.prod`)
- [ ] 컨테이너 환경별 빌드 스크립트 작성
- [ ] 데이터베이스 마이그레이션 스크립트 준비
- [ ] 백업 및 복구 절차 수립
- [ ] 모니터링 대시보드 구성 (Grafana)
- [ ] 알림 설정 (Slack/이메일)
- [ ] 로그 수집 시스템 구성
  - fluent-bit 설정 (컨테이너 로그 수집)
  - Loki 연동 설정
  - 개발환경: 상세 로그, 운영환경: Access Log 중심
- [ ] 장애 대응 매뉴얼 작성
- [ ] 성능 모니터링 기준 설정

### 최종 검증 체크리스트
- [ ] 모든 API 엔드포인트 정상 동작 확인
- [ ] 추천 알고리즘 성능 목표 달성 (p95 < 300ms)
- [ ] 동시 사용자 1000명 처리 가능 확인
- [ ] 캐시 적중률 80% 이상 달성
- [ ] 전체 시스템 가용성 99.9% 이상
- [ ] 보안 검사 모든 항목 통과
- [ ] 부하 테스트 모든 시나리오 통과
- [ ] 배포 환경에서 정상 동작 확인