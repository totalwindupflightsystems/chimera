import os
import tempfile
from pathlib import Path

from chimera.config import load_config

with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'chimera.yaml'
    p.write_text(
        'provider_discovery: false\nserver:\n  port: 8765\ndefaults:\n'
        '  dispatcher: yaml-model\n  default_worker: yaml-worker\n  default_aggregator: yaml-aggregator\n'
    )
    os.environ.pop('CHIMERA_PORT', None)
    os.environ.pop('CHIMERA_DISPATCHER', None)
    a = load_config(p)
    print('YAML only:', a.server.port, a.defaults.dispatcher)
    os.environ['CHIMERA_PORT'] = '9876'
    os.environ['CHIMERA_DISPATCHER'] = 'env-model'
    b = load_config(p)
    print('YAML + environment:', b.server.port, b.defaults.dispatcher)
