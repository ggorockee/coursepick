"""
데이터베이스 연결 설정

PostgreSQL 비동기 연결 및 세션 관리
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# SQLAlchemy Base 클래스
Base = declarative_base()

# 비동기 데이터베이스 엔진
engine = None
async_session_maker = None


def create_database_engine():
    """데이터베이스 엔진 생성"""
    global engine, async_session_maker
    
    if not settings.DATABASE_URL:
        logger.warning("DATABASE_URL이 설정되지 않았습니다")
        return
    
    logger.info("데이터베이스 엔진 생성 중", database_url=settings.DATABASE_URL.split('@')[0] + '@***')
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_pre_ping=True,  # 연결 상태 확인
        echo=settings.ENVIRONMENT == "development",  # 개발환경에서만 SQL 로그 출력
    )
    
    async_session_maker = sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    logger.info("데이터베이스 엔진 생성 완료")


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    비동기 데이터베이스 세션 의존성
    
    FastAPI 의존성으로 사용되는 데이터베이스 세션을 제공합니다.
    """
    if not async_session_maker:
        logger.error("데이터베이스 엔진이 초기화되지 않았습니다")
        raise RuntimeError("데이터베이스 엔진이 초기화되지 않았습니다")
    
    async with async_session_maker() as session:
        try:
            yield session
        except Exception as e:
            logger.error("데이터베이스 세션 오류", error=str(e))
            await session.rollback()
            raise
        finally:
            await session.close()


async def check_database_connection() -> bool:
    """
    데이터베이스 연결 상태 확인
    
    헬스체크에서 사용되는 데이터베이스 연결 확인 함수
    """
    if not engine:
        logger.warning("데이터베이스 엔진이 초기화되지 않았습니다")
        return False
    
    try:
        async with engine.begin() as conn:
            await conn.execute("SELECT 1")
        logger.info("데이터베이스 연결 확인 성공")
        return True
    except Exception as e:
        logger.error("데이터베이스 연결 확인 실패", error=str(e))
        return False


async def close_database_connection():
    """데이터베이스 연결 종료"""
    global engine, async_session_maker
    
    if engine:
        logger.info("데이터베이스 연결 종료 중")
        await engine.dispose()
        engine = None
        async_session_maker = None
        logger.info("데이터베이스 연결 종료 완료")


# 애플리케이션 시작 시 데이터베이스 엔진 초기화
def init_database():
    """데이터베이스 초기화"""
    create_database_engine()
