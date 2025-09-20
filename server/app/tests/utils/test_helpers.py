"""
테스트 헬퍼 함수들

테스트에서 공통으로 사용되는 유틸리티 함수들
"""

import json
import random
import string
from typing import Dict, Any, List
from datetime import datetime, timedelta


def generate_random_string(length: int = 10) -> str:
    """랜덤 문자열 생성"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def generate_random_email() -> str:
    """랜덤 이메일 주소 생성"""
    username = generate_random_string(8)
    domain = generate_random_string(5)
    return f"{username}@{domain}.com"


def generate_random_phone() -> str:
    """랜덤 전화번호 생성"""
    return f"010-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"


def generate_random_coordinates() -> tuple[float, float]:
    """서울 지역 내 랜덤 좌표 생성"""
    # 서울 지역 대략적인 좌표 범위
    lat_min, lat_max = 37.4, 37.7
    lng_min, lng_max = 126.8, 127.2
    
    lat = random.uniform(lat_min, lat_max)
    lng = random.uniform(lng_min, lng_max)
    
    return round(lat, 6), round(lng, 6)


def create_test_course_data(**overrides) -> Dict[str, Any]:
    """테스트용 코스 데이터 생성"""
    lat, lng = generate_random_coordinates()
    
    default_data = {
        "name": f"테스트 코스 {generate_random_string(5)}",
        "description": "테스트용 드라이브 코스입니다.",
        "polyline": "encoded_polyline_data_here",
        "distance_km": round(random.uniform(10.0, 50.0), 1),
        "duration_min": random.randint(20, 120),
        "vehicle_type": random.choice(["CAR", "BIKE"]),
        "difficulty_level": random.randint(1, 5),
        "scenic_score": round(random.uniform(5.0, 10.0), 1),
        "safety_score": round(random.uniform(5.0, 10.0), 1),
        "season_tags": random.sample(["봄", "여름", "가을", "겨울"], k=random.randint(1, 3)),
        "start_lat": lat,
        "start_lng": lng,
        "end_lat": lat + random.uniform(-0.1, 0.1),
        "end_lng": lng + random.uniform(-0.1, 0.1)
    }
    
    default_data.update(overrides)
    return default_data


def create_test_poi_data(**overrides) -> Dict[str, Any]:
    """테스트용 POI 데이터 생성"""
    lat, lng = generate_random_coordinates()
    
    default_data = {
        "name": f"테스트 POI {generate_random_string(5)}",
        "category": random.choice(["CAFE", "RESTAURANT", "GAS_STATION", "REPAIR_SHOP"]),
        "lat": lat,
        "lng": lng,
        "address": f"서울시 테스트구 테스트로 {random.randint(1, 999)}",
        "phone": generate_random_phone(),
        "rating": round(random.uniform(3.0, 5.0), 1),
        "business_hours": "09:00-22:00",
        "website": f"https://test-poi-{generate_random_string(5)}.com"
    }
    
    default_data.update(overrides)
    return default_data


def create_test_user_data(**overrides) -> Dict[str, Any]:
    """테스트용 사용자 데이터 생성"""
    default_data = {
        "device_id": f"test_device_{generate_random_string(10)}",
        "preferences": {
            "vehicle_type": random.choice(["CAR", "BIKE"]),
            "preferred_distance": random.randint(20, 60),
            "favorite_categories": random.sample(
                ["CAFE", "RESTAURANT", "GAS_STATION", "REPAIR_SHOP"], 
                k=random.randint(1, 3)
            )
        }
    }
    
    default_data.update(overrides)
    return default_data


def assert_response_structure(response_data: Dict[str, Any], expected_fields: List[str]):
    """응답 데이터 구조 검증"""
    for field in expected_fields:
        assert field in response_data, f"필수 필드 '{field}'가 응답에 없습니다"


def assert_datetime_format(datetime_str: str, field_name: str = "datetime"):
    """날짜시간 형식 검증"""
    try:
        datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
    except ValueError:
        raise AssertionError(f"{field_name} 형식이 올바르지 않습니다: {datetime_str}")


def assert_coordinate_format(lat: float, lng: float):
    """좌표 형식 검증"""
    assert isinstance(lat, (int, float)), "위도는 숫자여야 합니다"
    assert isinstance(lng, (int, float)), "경도는 숫자여야 합니다"
    assert -90 <= lat <= 90, f"위도는 -90~90 범위여야 합니다: {lat}"
    assert -180 <= lng <= 180, f"경도는 -180~180 범위여야 합니다: {lng}"


def mock_weather_data() -> Dict[str, Any]:
    """모의 날씨 데이터 생성"""
    return {
        "temperature": round(random.uniform(-10.0, 35.0), 1),
        "weather_condition": random.choice(["clear", "cloudy", "rainy", "snowy"]),
        "wind_speed": round(random.uniform(0.0, 20.0), 1),
        "humidity": random.randint(30, 90),
        "timestamp": datetime.now().isoformat()
    }


def mock_traffic_data() -> Dict[str, Any]:
    """모의 교통 데이터 생성"""
    return {
        "road_segment": f"segment_{generate_random_string(5)}",
        "traffic_level": random.choice(["LOW", "MEDIUM", "HIGH", "VERY_HIGH"]),
        "average_speed": round(random.uniform(20.0, 80.0), 1),
        "timestamp": datetime.now().isoformat()
    }


class MockExternalAPI:
    """외부 API 모킹을 위한 클래스"""
    
    @staticmethod
    def mock_weather_api_response(lat: float, lng: float) -> Dict[str, Any]:
        """날씨 API 응답 모킹"""
        return {
            "coord": {"lat": lat, "lon": lng},
            "weather": [{"main": "Clear", "description": "clear sky"}],
            "main": {
                "temp": round(random.uniform(15.0, 25.0), 1),
                "humidity": random.randint(40, 70)
            },
            "wind": {"speed": round(random.uniform(1.0, 5.0), 1)},
            "dt": int(datetime.now().timestamp())
        }
    
    @staticmethod
    def mock_traffic_api_response() -> Dict[str, Any]:
        """교통 API 응답 모킹"""
        return {
            "status": "OK",
            "routes": [{
                "legs": [{
                    "duration": {"value": random.randint(1800, 3600)},
                    "duration_in_traffic": {"value": random.randint(2000, 4000)}
                }]
            }]
        }
