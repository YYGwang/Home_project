from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 영광님 서버 환경에 맞춘 주소
SQLALCHEMY_DATABASE_URL = "postgresql://yyg_user:dudrhkd2975!@localhost:5432/yyg_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
