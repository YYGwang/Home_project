import os

import pandas as pd
import requests
from dotenv import load_dotenv
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from backend.database import SessionLocal
from models import PropertyModel

load_dotenv(override=True)
CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")


def get_location(address: str) -> tuple[float | None, float | None]:
    url = "https://maps.apigw.ntruss.com/map-geocode/v2/geocode"
    headers = {
        "X-NCP-APIGW-API-KEY-ID": CLIENT_ID,
        "X-NCP-APIGW-API-KEY": CLIENT_SECRET,
        "Accept": "application/json"
    }
    params = {"query": address}
    try:
        response = requests.get(url, headers=headers, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        if data.get('addresses') and len(data['addresses']) > 0:
            return float(data['addresses'][0]['y']), float(data['addresses'][0]['x'])
    except Exception:
        pass
    return None, None


def parse_int(value, default: int = 0) -> int:
    text = str(value).replace(',', '').strip()
    return int(text) if text.isdigit() else default


def save_to_db():
    print("1. 데이터를 불러와 전처리를 시작합니다...")
    df = pd.read_csv('data/home.csv', encoding='cp949')

    # 필요한 데이터만 추출 및 정리
    df = df[['시군구', '번지', '건물명', '보증금(만원)', '월세금(만원)', '전용면적(㎡)', '층']].copy()
    df['건물명'] = df['건물명'].fillna('이름없는 건물')
    df['검색주소'] = df['시군구'] + ' ' + df['번지'].fillna('')

    # ⭐️ 일단 상위 100개만 먼저 해봅시다 (성공하면 100을 len(df)로 바꾸세요)
    target_df = df

    print(f"2. 총 {len(target_df)}건의 좌표 변환 및 DB 저장을 시작합니다...")

    session = SessionLocal()
    try:
        for i, row in target_df.iterrows():
            lat, lng = get_location(row['검색주소'])

            if lat and lng:
                # DB 모델 객체 생성
                new_prop = PropertyModel(
                    name=row['건물명'],
                    address=row['검색주소'],
                    deposit=parse_int(row['보증금(만원)']),
                    monthly_rent=parse_int(row['월세금(만원)']),
                    geom=from_shape(Point(lng, lat), srid=4326),
                )
                session.add(new_prop)

            # 20개마다 중간 저장 및 진행 상황 출력
            if i % 20 == 0:
                session.commit()
                print(f"   > {i}번째 데이터 처리 중...")

        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    print("✅ 모든 데이터가 DB에 성공적으로 저장되었습니다!")


if __name__ == "__main__":
    save_to_db()
