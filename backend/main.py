from fastapi import FastAPI
from models import HostConfig
from scanner import scan

app = FastAPI()

@app.post("/scan")
def scan_endpoint_post(config: HostConfig):
  result = scan(config.model_dump())
  return result