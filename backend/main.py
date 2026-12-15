from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from models import HostConfig
from scanner import scan
from database import SessionLocal, Base, engine
from db_models import Scan

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
      "http://localhost:5173",
      "http://127.0.0.1:5173"
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)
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

@app.get("/scans")
def get_scans(db: Session = Depends(get_db)):
  scans = (
    db.query(Scan)
    .order_by(Scan.id.desc())
    .all()
  )
  return [{
    "id": record.id,
    "score": record.score,
    "rules_evaluated": record.rules_evaluated,
    "rules_total": record.rules_total,
    "created_at": record.created_at
  } for record in scans]

@app.get("/scan/{scan_id}")
def get_scan(scan_id: int, db: Session = Depends(get_db)):
  record = db.query(Scan).filter(Scan.id == scan_id).first()
  if not record:
    raise HTTPException(status_code=404, detail="Scan not found")
  
  return {
    "id": record.id,
    "score": record.score,
    "rules_evaluated": record.rules_evaluated,
    "rules_total": record.rules_total,
    "unknowns": record.unknowns,
    "findings": record.findings,
    "created_at": record.created_at
  }