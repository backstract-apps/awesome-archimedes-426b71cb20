

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-808b09cd935a475eabd16f2c72c6ea3f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2MTQ1MjUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5NGU1LTY4MDEtNzE3Zi04ZGIzLTA0YjczNzBhODRjNSJdfSwicnciOnsibnMiOlsiMDE5ZTk0ZTUtNjgwMS03MTdmLThkYjMtMDRiNzM3MGE4NGM1Il19fSwicmlkIjoiNGFiZjhlMDAtM2FhNC00NmM1LWI1YTEtNzJlYmVkYjhkNjFjIn0.pvwR67DhUZoSUUJEMthrPQRfeWmPeqR2uSbskiWdPOLj36rN2V8DAPA5-IfT8Ttorg7kSggvwtAYb4tutcNMDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

