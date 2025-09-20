"""
로깅 시스템 설정

환경별 로그 레벨과 포맷을 관리하는 모듈
"""

import logging
import sys
from typing import Dict, Any
import structlog
from structlog.stdlib import LoggerFactory

from app.core.config import settings


def setup_logging() -> None:
    """로깅 시스템 초기화"""
    
    # 기본 로깅 레벨 설정
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # 구조화된 로깅 설정
    if settings.LOG_FORMAT == "json":
        # JSON 형태의 구조화된 로깅 (운영환경)
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.JSONRenderer(ensure_ascii=False)
            ],
            context_class=dict,
            logger_factory=LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    else:
        # 텍스트 형태의 로깅 (개발환경)
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.dev.ConsoleRenderer(colors=True)
            ],
            context_class=dict,
            logger_factory=LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    
    # 기본 로거 설정
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )
    
    # FastAPI 관련 로거 설정
    logging.getLogger("uvicorn").setLevel(log_level)
    logging.getLogger("uvicorn.access").setLevel(log_level)
    
    # SQLAlchemy 로거 설정 (개발환경에서만 상세 로그)
    if settings.ENVIRONMENT == "development":
        logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)
    else:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """구조화된 로거 인스턴스 반환"""
    return structlog.get_logger(name)


def log_request_info(
    method: str,
    url: str,
    status_code: int,
    response_time: float,
    user_id: str = None,
    **kwargs
) -> None:
    """요청 정보 로깅"""
    logger = get_logger("api.request")
    
    log_data = {
        "method": method,
        "url": str(url),
        "status_code": status_code,
        "response_time_ms": round(response_time * 1000, 2),
        **kwargs
    }
    
    if user_id:
        log_data["user_id"] = user_id
    
    if status_code >= 400:
        logger.error("API 요청 오류", **log_data)
    else:
        logger.info("API 요청 완료", **log_data)


def log_database_operation(
    operation: str,
    table: str,
    duration: float = None,
    affected_rows: int = None,
    **kwargs
) -> None:
    """데이터베이스 작업 로깅"""
    logger = get_logger("database")
    
    log_data = {
        "operation": operation,
        "table": table,
        **kwargs
    }
    
    if duration is not None:
        log_data["duration_ms"] = round(duration * 1000, 2)
    
    if affected_rows is not None:
        log_data["affected_rows"] = affected_rows
    
    logger.info("데이터베이스 작업 완료", **log_data)


def log_external_api_call(
    service: str,
    endpoint: str,
    status_code: int,
    response_time: float,
    **kwargs
) -> None:
    """외부 API 호출 로깅"""
    logger = get_logger("external_api")
    
    log_data = {
        "service": service,
        "endpoint": endpoint,
        "status_code": status_code,
        "response_time_ms": round(response_time * 1000, 2),
        **kwargs
    }
    
    if status_code >= 400:
        logger.error("외부 API 호출 실패", **log_data)
    else:
        logger.info("외부 API 호출 성공", **log_data)


def log_cache_operation(
    operation: str,
    key: str,
    hit: bool = None,
    ttl: int = None,
    **kwargs
) -> None:
    """캐시 작업 로깅"""
    logger = get_logger("cache")
    
    log_data = {
        "operation": operation,
        "key": key,
        **kwargs
    }
    
    if hit is not None:
        log_data["cache_hit"] = hit
    
    if ttl is not None:
        log_data["ttl_seconds"] = ttl
    
    logger.info("캐시 작업 완료", **log_data)
