

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-5fa9a9ada1b64655aa0bff904710c6bf-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzAxODA1NTMsInAiOnsicm9hIjp7Im5zIjpbImNkZmI0OGJkLTRkZTEtNDM5Ni05OTAyLWJhMTA2YTgzODI5ZiJdfSwicnciOnsibnMiOlsiY2RmYjQ4YmQtNGRlMS00Mzk2LTk5MDItYmExMDZhODM4MjlmIl19fSwicmlkIjoiODNkOGE4ZjEtNzY3Yi00N2VhLWIxNGUtMzMzNTgyYTc0ZWQ1In0.ytEQe0-sswdls3nyJbVayupQ0DJ0p19MzagaRv6gj4PIRGJ1CMkYn5Y-IwGJS2d_950JOb4LEmGQS9LGy7vIBg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

