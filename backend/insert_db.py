import os

import pandas as pd
import requests
from dotenv import load_dotenv
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

# 수정 전: from backend.app.core.database import ...
# 수정 후:
from database import Base, SessionLocal, engine
from models import PropertyModel


# 1. 환경 변수 및 DB, API 연결 설정
load_dotenv(override=True)
CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")


# 테이블 생성
Base.metadata.create_all(bind=engine)


# 3. 네이버 API 위경도 변환 함수 (영광님 로직)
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


def load_data():
    csv_path = "data/home.csv"
    print("1. 데이터를 불러옵니다...")
    df = pd.read_csv(csv_path, encoding='cp949')
    if '검색주소' not in df.columns:
        df['검색주소'] = df['시군구'].fillna('') + ' ' + df['번지'].fillna('')

    # 테스트를 위해 상위 100개만 먼저 추출 (나중에 df 전체로 바꾸세요)
    target_df = df.iloc[4841:]
    print(f"2. 총 {len(target_df)}건의 좌표 변환 및 DB 저장을 시작합니다...")

    session = SessionLocal()

    try:
        for i, row in target_df.iterrows():
            address = row.get('검색주소')
            if pd.isna(address):
                continue

            # API 호출하여 위경도 받아오기
            lat, lng = get_location(address)

            if lat and lng:
                pt = Point(lng, lat)

                prop = PropertyModel(
                    name=str(row.get('건물명', '이름없는 건물')),
                    address=str(address),
                    deposit=parse_int(row.get('보증금(만원)', '0')),
                    monthly_rent=parse_int(row.get('월세금(만원)', '0')),
                    geom=from_shape(pt, srid=4326)
                )
                session.add(prop)

            # 20개마다 중간 저장 (진행 상황 체크용)
            if i > 0 and i % 20 == 0:
                session.commit()
                print(f"   > {i}번째 데이터 처리 중...")

        session.commit()
        print("✅ 모든 데이터가 DB에 성공적으로 저장되었습니다!")

    except Exception as e:
        session.rollback()
        print(f"에러 발생: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    load_data()
