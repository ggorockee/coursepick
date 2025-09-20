# 멀티스테이지 빌드를 사용한 Docker 이미지
FROM python:3.12-slim as base

# 시스템 패키지 업데이트 및 필수 패키지 설치
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 작업 디렉터리 설정
WORKDIR /app

# Python 환경 설정
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

# 의존성 파일 복사
COPY requirements-common.txt .

# 공통 의존성 설치
RUN pip install --no-cache-dir -r requirements-common.txt

# 개발 환경 이미지
FROM base as development

# 개발 의존성 설치
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

# 애플리케이션 코드 복사
COPY . .

# 개발 서버 실행
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# 운영 환경 이미지
FROM base as production

# 운영 의존성 설치
COPY requirements-prod.txt .
RUN pip install --no-cache-dir -r requirements-prod.txt

# 애플리케이션 코드 복사
COPY app/ ./app/
COPY alembic.ini ./

# 비root 사용자 생성
RUN groupadd -r appuser && useradd -r -g appuser appuser
RUN chown -R appuser:appuser /app
USER appuser

# 헬스체크 설정
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/v1/health || exit 1

# 운영 서버 실행
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]

# 기본 이미지는 개발 환경
FROM development
