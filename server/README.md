# 드라이브&라이딩 허브 API

자동차/오토바이 기반 주말 드라이브 코스 + 카페/맛집 큐레이션 서비스

## 📋 프로젝트 개요

30-50대 타겟 사용자를 위한 주말 드라이브 코스 추천 서비스입니다. 날씨/교통 정보를 반영한 실시간 추천 시스템과 코스별 카페/맛집 POI 정보를 제공합니다.

## 🛠 기술 스택

- **Backend**: FastAPI (Python 3.12)
- **Database**: PostgreSQL + SQLAlchemy (async)
- **Cache**: Redis
- **Migration**: Alembic
- **Container**: Docker + Docker Compose
- **Testing**: pytest + pytest-asyncio

## 🚀 빠른 시작

### 1. 환경 설정

```bash
# conda 가상환경 생성 및 활성화
conda create -n coursepick python=3.12
conda activate coursepick

# 의존성 설치
pip install -r requirements.txt
```

### 2. 환경변수 설정

```bash
# 개발용 환경변수 파일 복사 및 수정
cp .env.dev .env.local
# .env.local 파일에서 실제 API 키와 데이터베이스 정보 설정
```

### 3. 데이터베이스 설정

```bash
# Docker Compose로 PostgreSQL과 Redis 실행
docker-compose up -d postgres redis

# 데이터베이스 마이그레이션 (Phase 2에서 구현 예정)
# alembic upgrade head
```

### 4. 애플리케이션 실행

```bash
# 개발 서버 실행
python app/main.py

# 또는 uvicorn 직접 실행
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📁 프로젝트 구조

```
app/
├── main.py                 # FastAPI 애플리케이션 진입점
├── core/
│   ├── config.py          # 환경설정 관리
│   ├── logging.py         # 로깅 설정
│   └── security.py        # 인증/보안 설정 (Phase 5에서 구현)
├── api/
│   └── v1/
│       ├── health.py      # 헬스체크 엔드포인트
│       ├── routes_courses.py    # 코스 관련 API (Phase 3에서 구현)
│       ├── routes_pois.py       # POI 관련 API (Phase 3에서 구현)
│       ├── routes_bookmarks.py  # 북마크 API (Phase 5에서 구현)
│       └── routes_histories.py  # 히스토리 API (Phase 5에서 구현)
├── db/
│   ├── models/            # SQLAlchemy 모델 (Phase 2에서 구현)
│   ├── migrations/        # Alembic 마이그레이션
│   └── database.py        # DB 연결 설정
├── services/
│   ├── recommendation.py  # 추천 서비스 (Phase 4에서 구현)
│   ├── weather_ingest.py  # 날씨 데이터 수집 (Phase 3에서 구현)
│   └── traffic_ingest.py  # 교통 데이터 수집 (Phase 3에서 구현)
├── schemas/               # Pydantic 스키마 (Phase 2에서 구현)
├── tests/                 # 테스트 코드
│   ├── conftest.py        # pytest 설정 및 픽스처
│   ├── test_health.py     # 헬스체크 테스트
│   ├── test_data/         # 테스트용 더미 데이터
│   └── utils/             # 테스트 유틸리티
└── utils/                 # 유틸리티 함수
```

## 🔧 개발 도구

### 코드 품질 도구

```bash
# 코드 포매팅
black app/
isort app/

# 린팅
flake8 app/
mypy app/

# 보안 검사
bandit -r app/
```

### 테스트 실행

```bash
# 전체 테스트 실행
pytest

# 커버리지 포함 테스트
pytest --cov=app --cov-report=html

# 특정 테스트 파일 실행
pytest app/tests/test_health.py -v
```

## 🐳 Docker 사용법

### 개발 환경

```bash
# 전체 서비스 실행 (앱 + DB + Redis)
docker-compose up

# 백그라운드 실행
docker-compose up -d

# 로그 확인
docker-compose logs -f app
```

### 운영 환경

```bash
# 운영용 이미지 빌드
docker build --target production -t coursepick-api:latest .

# 운영용 컨테이너 실행
docker run -p 8000:8000 --env-file .env.prod coursepick-api:latest
```

## 📊 API 문서

애플리케이션 실행 후 다음 URL에서 API 문서를 확인할 수 있습니다:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔍 헬스체크 엔드포인트

- `GET /v1/health` - 기본 헬스체크
- `GET /v1/health/detailed` - 상세 헬스체크
- `GET /v1/health/ready` - Kubernetes Readiness Probe
- `GET /v1/health/live` - Kubernetes Liveness Probe

## 🚧 개발 진행 상황

### ✅ Phase 1: 프로젝트 부트스트랩 (완료)
- [x] FastAPI 프로젝트 초기 구조 생성
- [x] 가상환경 설정 및 의존성 통합 관리
- [x] 디렉터리 구조 구성
- [x] 환경변수 관리 (.env 파일들)
- [x] 로깅 시스템 구성 (JSON 구조화)
- [x] Docker 컨테이너 설정
- [x] pytest 테스트 환경 구성
- [x] 기본 헬스체크 엔드포인트 구현
- [x] PostgreSQL 연결 설정
- [x] Alembic 초기화 및 설정

### 🔄 Phase 2: 데이터 모델 및 스키마 정의 (예정)
- [ ] SQLAlchemy 모델 정의
- [ ] Pydantic 스키마 정의
- [ ] 데이터베이스 마이그레이션

### 🔄 Phase 3: 기본 CRUD 및 데이터 수집 (예정)
- [ ] 코스/POI CRUD 구현
- [ ] 외부 데이터 수집 시스템
- [ ] 데이터 검증 및 저장

## 🤝 기여 가이드

1. 이 저장소를 포크합니다
2. 새로운 기능 브랜치를 생성합니다 (`git checkout -b feature/새기능`)
3. 변경사항을 커밋합니다 (`git commit -am '새기능: 기능 설명'`)
4. 브랜치에 푸시합니다 (`git push origin feature/새기능`)
5. Pull Request를 생성합니다

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 있습니다.

## 📞 문의

프로젝트에 대한 문의사항이 있으시면 이슈를 생성해 주세요.
