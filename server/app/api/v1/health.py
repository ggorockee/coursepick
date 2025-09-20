"""
헬스체크 API 엔드포인트

시스템 상태 확인을 위한 헬스체크 기능
"""

from datetime import datetime
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter()


class HealthResponse(BaseModel):
    """헬스체크 응답 모델"""
    status: str
    timestamp: datetime
    version: str
    environment: str
    services: Dict[str, str]


class DetailedHealthResponse(BaseModel):
    """상세 헬스체크 응답 모델"""
    status: str
    timestamp: datetime
    version: str
    environment: str
    services: Dict[str, Dict[str, Any]]
    uptime_seconds: float


@router.get("/health", response_model=HealthResponse, summary="기본 헬스체크")
async def health_check() -> HealthResponse:
    """
    기본 헬스체크 엔드포인트
    
    시스템의 기본적인 상태를 확인합니다.
    """
    try:
        logger.info("헬스체크 요청 처리 중")
        
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version=settings.VERSION,
            environment=settings.ENVIRONMENT,
            services={
                "api": "healthy",
                "database": "not_configured",  # Phase 2에서 구현 예정
                "redis": "not_configured",     # Phase 4에서 구현 예정
            }
        )
    except Exception as e:
        logger.error("헬스체크 처리 중 오류 발생", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="서비스를 사용할 수 없습니다"
        )


@router.get("/health/detailed", response_model=DetailedHealthResponse, summary="상세 헬스체크")
async def detailed_health_check() -> DetailedHealthResponse:
    """
    상세 헬스체크 엔드포인트
    
    시스템의 상세한 상태 정보를 제공합니다.
    """
    try:
        logger.info("상세 헬스체크 요청 처리 중")
        
        # 시스템 시작 시간 계산 (임시로 0으로 설정, 실제로는 앱 시작 시간 추적 필요)
        uptime_seconds = 0.0
        
        services_detail = {
            "api": {
                "status": "healthy",
                "response_time_ms": 1.0,
                "last_check": datetime.now().isoformat()
            },
            "database": {
                "status": "not_configured",
                "message": "Phase 2에서 구현 예정"
            },
            "redis": {
                "status": "not_configured", 
                "message": "Phase 4에서 구현 예정"
            }
        }
        
        return DetailedHealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version=settings.VERSION,
            environment=settings.ENVIRONMENT,
            services=services_detail,
            uptime_seconds=uptime_seconds
        )
    except Exception as e:
        logger.error("상세 헬스체크 처리 중 오류 발생", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="서비스를 사용할 수 없습니다"
        )


@router.get("/health/ready", summary="준비 상태 확인")
async def readiness_check() -> Dict[str, str]:
    """
    Kubernetes Readiness Probe용 엔드포인트
    
    서비스가 트래픽을 받을 준비가 되었는지 확인합니다.
    """
    try:
        # Phase 2에서 데이터베이스 연결 확인 로직 추가 예정
        # Phase 4에서 Redis 연결 확인 로직 추가 예정
        
        logger.info("준비 상태 확인 완료")
        return {"status": "ready"}
    except Exception as e:
        logger.error("준비 상태 확인 중 오류 발생", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="서비스가 준비되지 않았습니다"
        )


@router.get("/health/live", summary="생존 상태 확인")
async def liveness_check() -> Dict[str, str]:
    """
    Kubernetes Liveness Probe용 엔드포인트
    
    서비스가 살아있는지 확인합니다.
    """
    try:
        logger.info("생존 상태 확인 완료")
        return {"status": "alive"}
    except Exception as e:
        logger.error("생존 상태 확인 중 오류 발생", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="서비스가 응답하지 않습니다"
        )
