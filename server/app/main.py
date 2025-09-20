"""
드라이브&라이딩 허브 - FastAPI 애플리케이션 진입점

자동차/오토바이 기반 주말 드라이브 코스 + 카페/맛집 큐레이션 서비스
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import init_database, close_database_connection
from app.api.v1 import health

# 로깅 설정
setup_logging()

# FastAPI 애플리케이션 생성
app = FastAPI(
    title="드라이브&라이딩 허브 API",
    description="자동차/오토바이 기반 주말 드라이브 코스 + 카페/맛집 큐레이션 서비스",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
)

# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 라우터 등록
app.include_router(health.router, prefix="/v1", tags=["health"])


@app.on_event("startup")
async def startup_event():
    """애플리케이션 시작 시 실행되는 이벤트"""
    print("🚀 드라이브&라이딩 허브 API 서버가 시작되었습니다!")
    
    # 데이터베이스 초기화
    init_database()
    print("📊 데이터베이스 연결이 초기화되었습니다!")


@app.on_event("shutdown")
async def shutdown_event():
    """애플리케이션 종료 시 실행되는 이벤트"""
    print("🛑 드라이브&라이딩 허브 API 서버가 종료되었습니다!")
    
    # 데이터베이스 연결 종료
    await close_database_connection()
    print("📊 데이터베이스 연결이 종료되었습니다!")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.ENVIRONMENT == "development" else False,
    )
