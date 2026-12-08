
import json, os
from fastapi import Depends, FastAPI, Request
from fastapi.testclient import TestClient
import chimera
from chimera.config import AuthConfig, AuthKeyEntry, ChimeraConfig, Defaults, RateLimitConfig
from chimera.api.dependencies import require_api_key
from chimera.api.rate_limit import RateLimiter
from chimera.api.server import _check_rate_limit
print("imported_from="+chimera.__file__)
app=FastAPI()
app.state.config=ChimeraConfig(defaults=Defaults(dispatcher="test/dispatcher",default_worker="test/worker",default_aggregator="test/aggregator"),auth=AuthConfig(enabled=True,mode="list",keys=[AuthKeyEntry(key="test-a",name="alpha"),AuthKeyEntry(key="test-b",name="beta"),AuthKeyEntry(key="test-a2",name="alpha")]))
app.state.rate_limiter=RateLimiter(RateLimitConfig(enabled=True,requests_per_minute=1,burst_size=1))
@app.get("/probe")
def probe(request: Request, identity: str=Depends(require_api_key)):
    _check_rate_limit(request, identity)
    return {"identity":identity}
c=TestClient(app)
for label,key in [("alpha","test-a"),("alpha_duplicate_name","test-a2"),("beta","test-b"),("beta_repeat","test-b")]:
    r=c.get("/probe",headers={"X-API-Key":key})
    print(label+" status="+str(r.status_code)+" body="+json.dumps(r.json(),sort_keys=True)+" retry_after_header="+repr(r.headers.get("Retry-After"))+" body_has_retry_after="+str("retry_after" in r.text))
print("bucket_count="+str(app.state.rate_limiter.bucket_count()))
app.state.config.auth.enabled=False
c=TestClient(app)
r=c.get("/probe")
print("anonymous status="+str(r.status_code)+" body="+json.dumps(r.json(),sort_keys=True))
