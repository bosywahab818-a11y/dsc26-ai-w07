"""Validated shortage prediction service with safe fallback behavior."""
from __future__ import annotations
import time
from typing import Literal
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel,ConfigDict,Field
from nour.fallback import rule_based_risk
from nour.guards import redact

class PredictRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    branch_id: str=Field(pattern=r"^BR-\d{3}$")
    item_code: str=Field(pattern=r"^[A-Z]{2}-\d{5}$")
    weeks_of_cover: float=Field(ge=0,le=52)
    supplier_lead_time_days: int=Field(ge=0,le=180)
    orders_last_4w: int=Field(ge=0)
    supplier_fill_rate: float=Field(ge=0,le=1)
    pharmacist_note: str=Field(default="",max_length=500)

class PredictResponse(BaseModel):
    risk: float
    band: Literal["low","medium","high"]
    source: Literal["model","fallback"]
    note_redacted: str
    model_version: str

def band_for(risk: float)->str:
    return "low" if risk<0.3 else ("medium" if risk<0.7 else "high")

class ShortageService:
    def __init__(self,model,model_version: str,training_ranges: dict[str,tuple[float,float]]):
        self.model=model; self.model_version=model_version; self.training_ranges=dict(training_ranges); self.log=[]
    def predict(self,req: PredictRequest)->PredictResponse:
        started=time.perf_counter()
        features={"weeks_of_cover":req.weeks_of_cover,"supplier_lead_time_days":req.supplier_lead_time_days,
                  "orders_last_4w":req.orders_last_4w,"supplier_fill_rate":req.supplier_fill_rate}
        safe_note,_=redact(req.pharmacist_note); reason=None; source="model"; risk=None
        if any(name in features and not (lo<=features[name]<=hi) for name,(lo,hi) in self.training_ranges.items()):
            source="fallback"; reason="out_of_range"
        else:
            row=np.asarray([[features[k] for k in ("weeks_of_cover","supplier_lead_time_days","orders_last_4w","supplier_fill_rate")]],dtype=float)
            try:
                raw=self.model.predict_proba(row); value=float(np.asarray(raw)[0,1])
                if not np.isfinite(value) or value<0 or value>1: source="fallback"; reason="invalid_output"
                else: risk=value
            except Exception:
                source="fallback"; reason="model_error"
        if source=="fallback":
            risk=float(rule_based_risk(req.weeks_of_cover,req.supplier_fill_rate,req.supplier_lead_time_days))
        latency=(time.perf_counter()-started)*1000
        self.log.append({"branch_id":req.branch_id,"item_code":req.item_code,"risk":float(risk),"source":source,
                         "reason":reason,"note":safe_note,"latency_ms":float(latency)})
        return PredictResponse(risk=float(risk),band=band_for(float(risk)),source=source,
                               note_redacted=safe_note,model_version=self.model_version)
    def metrics(self)->dict:
        n=len(self.log); fb=sum(x["source"]=="fallback" for x in self.log)
        lat=[x["latency_ms"] for x in self.log]
        return {"requests":n,"fallbacks":fb,"fallback_rate":fb/n if n else 0.0,
                "p95_latency_ms":float(np.percentile(lat,95)) if lat else 0.0}

def create_app(service: ShortageService)->FastAPI:
    app=FastAPI(title="Nour Pharmacy shortage service")
    @app.post("/predict",response_model=PredictResponse)
    def predict(req: PredictRequest): return service.predict(req)
    @app.get("/health")
    def health(): return {"status":"ok","model_version":service.model_version}
    @app.get("/metrics")
    def metrics(): return service.metrics()
    return app
