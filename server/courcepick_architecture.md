# 드라이브&라이딩 허브 – 아키텍처/백엔드 설계

**작성일:** 2025-09-20  
**기술스택:** FastAPI (async), PostgreSQL, Alembic, SQLAlchemy, Redis(선택), k8s

---

## 프로젝트 개요

- **목표:** 자동차/오토바이 기반 주말 드라이브 코스 + 카페/맛집 큐레이션 서비스
- **앱 이름 후보:** 주말길, RideWay, DriveOn 등
- **타겟:** 30–50대, 주말 여가/취미 사용자
- **서비스 범위(MVP):**
  - 차량/바이크 코스 DB
  - 추천 API (날씨/교통 반영)
  - 코스 상세 + 경유 카페/맛집
  - 즐겨찾기/히스토리 저장

---

## 아키텍처 개요

- **API 서버:** FastAPI (비동기)
- **DB:** PostgreSQL + Alembic 마이그레이션
- **ORM:** SQLAlchemy[async], asyncpg
- **캐시:** Redis (추천 결과 캐시)
- **관측:** Prometheus, Grafana, Loki/JSON logs
- **배포:** Kubernetes (HPA, CronJobs)

### 데이터 플로우
1. CronJob → 날씨/교통 스냅샷 수집 → Postgres 저장
2. 코스·POI 카탈로그 업데이트
3. 앱이 `/courses/recommendations` 호출 → 추천 결과 응답
4. 상세 페이지에서 카페/맛집 POI 제공

---

## 데이터 모델 요약

- **courses**: 드라이브/바이크 코스 (polyline, 거리, 점수 등)
- **pois**: 카페, 맛집, 주유소, 정비소 등
- **course_pois**: 코스와 POI 연결 캐시
- **weather_snapshots**, **traffic_snapshots**: 환경 데이터
- **bookmarks**, **histories**: 사용자 즐겨찾기/히스토리
- **users**, **devices**: 인증/익명 기기 지원

---

## 추천 로직 (MVP 버전)

```text
final_score = w1*weather_score + w2*traffic_score +
               w3*scenic_score + w4*safety_score +
               w5*distance_fit + w6*season_fit
```

- 날씨/교통 조건은 감점 요인
- 시즌 태그(벚꽃/단풍/야경 등)와 현재 시즌 매칭
- 바이크는 안전 점수 가중치 강화

---

## API 엔드포인트 명세 (v1)

### 헬스체크
- `GET /health`

### 추천 코스
- `GET /courses/recommendations`
  - Params: `lat,lng,vehicle_type(CAR|BIKE),desired_time_min,max_results`
  - Response: 추천 코스 + 점수 + POI

### 코스 상세
- `GET /courses/{course_id}`

### 코스 경유지 POI
- `GET /courses/{course_id}/pois`

### POI 검색
- `GET /pois?q=검색어&category=CAFE&lat&lng&radius_m=1000`

### 북마크
- `POST /bookmarks`, `GET /bookmarks`, `DELETE /bookmarks/{id}`

### 히스토리
- `POST /histories`, `GET /histories?status=COMPLETED`

---

## 테스트 명세

- **추천 API**: 정상 응답, 날씨/교통 감점 검증, 캐시 적중 시간 비교
- **코스 상세/POI**: 경로 근접 필터, 정렬 정확성 검증
- **북마크/히스토리**: 기기별 분리, 인증 실패 케이스
- **성능**: 추천 API p95 < 300ms

---

## 개발 순서

1. 프로젝트 부트스트랩 (FastAPI, Alembic, pytest)
2. DB/모델 정의
3. 코스/POI CRUD
4. 날씨/교통 인제스트
5. 추천 서비스 + 캐시
6. API 라우트 구현
7. 통합 테스트
8. 배포(k8s + Helm)

---

## 디렉터리 구조 예시

```
app/
  main.py
  api/v1/
    routes_courses.py
    routes_pois.py
  core/
    config.py
    logging.py
  db/
    models/
    migrations/
  services/
    recommendation.py
    weather_ingest.py
  tests/
    test_recommendations.py
```

---

## 배포 체크리스트

- [ ] 환경변수: DB_URL, API_KEY, JWT_SECRET
- [ ] k8s: HPA, Liveness/Readiness Probe
- [ ] 로깅: JSON 구조화
- [ ] 모니터링: /metrics (Prometheus)
- [ ] 관리자 라우트 보호
