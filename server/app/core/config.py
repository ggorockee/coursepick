"""
환경설정 관리

환경별 설정을 통합 관리하는 모듈
"""

import os
from typing import List, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """애플리케이션 설정 클래스"""
    
    # 기본 설정
    PROJECT_NAME: str = "드라이브&라이딩 허브"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"  # development, staging, production
    DEBUG: bool = True
    
    # 서버 설정
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # 데이터베이스 설정
    DATABASE_URL: Optional[str] = None
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Redis 설정
    REDIS_URL: Optional[str] = None
    REDIS_CACHE_TTL: int = 1800  # 30분
    
    # 외부 API 키
    WEATHER_API_KEY: Optional[str] = None
    TRAFFIC_API_KEY: Optional[str] = None
    
    # JWT 설정
    JWT_SECRET: Optional[str] = None
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7일
    
    # 로깅 설정
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json, text
    
    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v):
        """환경 설정 검증"""
        allowed_envs = ["development", "staging", "production"]
        if v not in allowed_envs:
            raise ValueError(f"ENVIRONMENT must be one of {allowed_envs}")
        return v
    
    class Config:
        # 환경변수 파일 우선순위
        env_file = [
            ".env.local",  # 로컬 개발용 (최우선)
            f".env.{os.getenv('ENVIRONMENT', 'development')}",  # 환경별
            ".env.common",  # 공통 설정
            ".env"  # 기본 설정
        ]
        env_file_encoding = "utf-8"
        case_sensitive = True


# 전역 설정 인스턴스
settings = Settings()
