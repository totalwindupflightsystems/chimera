import runpy, time
p='tests/test_health_endpoint_budget.py'
f=runpy.run_path(p)
cfg=f['_config'](models={'slow/one':'slowp'},health_timeout_s=10.0,health_probe_grace_s=1.0)
gateway=f['_HangingGateway']()
app=f['create_app'](config=cfg,engine=f['Engine'](cfg,gateway))
with f['TestClient'](app) as client:
    for i in range(2):
        start=time.perf_counter(); r=client.get('/v1/health/ready'); elapsed=time.perf_counter()-start
        print(f'request={i+1} status={r.status_code} elapsed_s={elapsed:.3f} gateway_calls={gateway.completion_calls} body={r.json()}')
