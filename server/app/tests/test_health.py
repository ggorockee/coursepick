"""
헬스체크 API 테스트

헬스체크 엔드포인트의 동작을 검증하는 테스트
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime


class TestHealthEndpoints:
    """헬스체크 엔드포인트 테스트 클래스"""
    
    def test_basic_health_check(self, client: TestClient):
        """기본 헬스체크 테스트"""
        response = client.get("/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert data["version"] == "1.0.0"
        assert data["environment"] in ["development", "test"]
        assert "services" in data
        assert data["services"]["api"] == "healthy"
    
    def test_detailed_health_check(self, client: TestClient):
        """상세 헬스체크 테스트"""
        response = client.get("/v1/health/detailed")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert data["version"] == "1.0.0"
        assert "uptime_seconds" in data
        assert "services" in data
        
        # 서비스별 상세 정보 확인
        services = data["services"]
        assert "api" in services
        assert services["api"]["status"] == "healthy"
        assert "response_time_ms" in services["api"]
        assert "last_check" in services["api"]
    
    def test_readiness_check(self, client: TestClient):
        """준비 상태 확인 테스트"""
        response = client.get("/v1/health/ready")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "ready"
    
    def test_liveness_check(self, client: TestClient):
        """생존 상태 확인 테스트"""
        response = client.get("/v1/health/live")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "alive"
    
    def test_health_response_format(self, client: TestClient):
        """헬스체크 응답 형식 검증"""
        response = client.get("/v1/health")
        data = response.json()
        
        # 필수 필드 존재 확인
        required_fields = ["status", "timestamp", "version", "environment", "services"]
        for field in required_fields:
            assert field in data, f"필수 필드 '{field}'가 응답에 없습니다"
        
        # 타임스탬프 형식 확인
        timestamp_str = data["timestamp"]
        try:
            datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except ValueError:
            pytest.fail(f"타임스탬프 형식이 올바르지 않습니다: {timestamp_str}")
    
    def test_health_check_performance(self, client: TestClient):
        """헬스체크 성능 테스트"""
        import time
        
        start_time = time.time()
        response = client.get("/v1/health")
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # ms 단위
        
        assert response.status_code == 200
        assert response_time < 100, f"헬스체크 응답 시간이 너무 깁니다: {response_time}ms"
