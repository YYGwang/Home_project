from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 우리가 설정한 서버 DB 주소입니다.
SQLALCHEMY_DATABASE_URL = "postgresql://yyg_user:dudrhkd2975!@localhost:5432/yyg"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
