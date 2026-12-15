from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session
from models import HostConfig
from scanner import scan
from database import SessionLocal, Base, engine
from db_models import Scan

app = FastAPI()
Base.metadata.create_all(bind=engine)

def get_db():
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()

@app.post("/scan")
def scan_endpoint_post(config: HostConfig, db: Session = Depends(get_db)):
  result = scan(config.model_dump())
  scan_record = Scan(
    ruleset_version="1.0",
    input_config=config.model_dump(),
    score=result["score"],
    rules_evaluated=result["rules_evaluated"],
    rules_total=result["rules_total"],
    unknowns=result["unknowns"],
    findings=result["findings"])
  db.add(scan_record)
  db.commit()
  db.refresh(scan_record)
  result["scan_id"] = scan_record.id
  return result
