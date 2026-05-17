from backend.database import engine, Base


def init_models():
    print("테이블 생성을 시작합니다...")
    Base.metadata.create_all(bind=engine)
    print("🎉 성공적으로 테이블이 생성되었습니다!")


if __name__ == "__main__":
    init_models()
