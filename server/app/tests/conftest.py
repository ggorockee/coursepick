"""
pytest 설정 및 픽스처

테스트 환경 설정과 공통 픽스처를 정의하는 모듈
"""

import asyncio
import pytest
import pytest_asyncio
from typing import AsyncGenerator, Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.config import settings


# 테스트용 SQLite 인메모리 데이터베이스 URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """
    세션 범위의 이벤트 루프 픽스처
    
    비동기 테스트를 위한 이벤트 루프를 생성합니다.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def async_engine():
    """
    테스트용 비동기 데이터베이스 엔진 픽스처
    
    SQLite 인메모리 데이터베이스를 사용합니다.
    """
    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=StaticPool,
        connect_args={
            "check_same_thread": False,
        },
        echo=False,  # 테스트 시 SQL 로그 비활성화
    )
    
    # Phase 2에서 테이블 생성 로직 추가 예정
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    await engine.dispose()


@pytest.fixture
async def async_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    테스트용 비동기 데이터베이스 세션 픽스처
    
    각 테스트마다 새로운 세션을 생성하고 롤백합니다.
    """
    async_session_maker = sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with async_session_maker() as session:
        yield session
        await session.rollback()


@pytest.fixture
def client() -> TestClient:
    """
    FastAPI 테스트 클라이언트 픽스처
    
    API 엔드포인트 테스트를 위한 클라이언트를 생성합니다.
    """
    return TestClient(app)


@pytest.fixture
def test_settings():
    """
    테스트용 설정 픽스처
    
    테스트 환경에 맞는 설정을 제공합니다.
    """
    # 테스트용 설정 오버라이드
    original_env = settings.ENVIRONMENT
    original_debug = settings.DEBUG
    
    settings.ENVIRONMENT = "test"
    settings.DEBUG = True
    
    yield settings
    
    # 원래 설정 복원
    settings.ENVIRONMENT = original_env
    settings.DEBUG = original_debug


@pytest.fixture
def sample_course_data():
    """
    테스트용 코스 데이터 픽스처
    
    Phase 2에서 구현 예정
    """
    return {
        "name": "한강 드라이브 코스",
        "description": "한강을 따라 달리는 아름다운 드라이브 코스",
        "distance_km": 25.5,
        "duration_min": 45,
        "vehicle_type": "CAR",
        "difficulty_level": 2,
        "scenic_score": 8.5,
        "safety_score": 9.0,
        "season_tags": ["봄", "가을"]
    }


@pytest.fixture
def sample_poi_data():
    """
    테스트용 POI 데이터 픽스처
    
    Phase 2에서 구현 예정
    """
    return {
        "name": "리버사이드 카페",
        "category": "CAFE",
        "lat": 37.5665,
        "lng": 126.9780,
        "address": "서울시 중구 세종대로 110",
        "phone": "02-1234-5678",
        "rating": 4.5
    }


@pytest.fixture
def sample_user_data():
    """
    테스트용 사용자 데이터 픽스처
    
    Phase 2에서 구현 예정
    """
    return {
        "device_id": "test_device_12345",
        "preferences": {
            "vehicle_type": "CAR",
            "preferred_distance": 30,
            "favorite_categories": ["CAFE", "RESTAURANT"]
        }
    }


class TestDataGenerator:
    """테스트용 더미 데이터 생성 클래스"""
    
    @staticmethod
    def generate_courses(count: int = 5):
        """테스트용 코스 데이터 생성"""
        courses = []
        for i in range(count):
            courses.append({
                "name": f"테스트 코스 {i+1}",
                "description": f"테스트용 드라이브 코스 {i+1}",
                "distance_km": 20.0 + i * 5,
                "duration_min": 30 + i * 10,
                "vehicle_type": "CAR" if i % 2 == 0 else "BIKE",
                "difficulty_level": (i % 5) + 1,
                "scenic_score": 7.0 + (i % 3),
                "safety_score": 8.0 + (i % 2),
                "season_tags": ["봄", "여름", "가을", "겨울"][i % 4:i % 4 + 2]
            })
        return courses
    
    @staticmethod
    def generate_pois(count: int = 10):
        """테스트용 POI 데이터 생성"""
        categories = ["CAFE", "RESTAURANT", "GAS_STATION", "REPAIR_SHOP"]
        pois = []
        
        for i in range(count):
            pois.append({
                "name": f"테스트 POI {i+1}",
                "category": categories[i % len(categories)],
                "lat": 37.5665 + (i * 0.01),
                "lng": 126.9780 + (i * 0.01),
                "address": f"서울시 테스트구 테스트로 {i+1}",
                "phone": f"02-{1000+i}-{5000+i}",
                "rating": 3.5 + (i % 3) * 0.5
            })
        return pois


@pytest.fixture
def test_data_generator():
    """테스트 데이터 생성기 픽스처"""
    return TestDataGenerator()
