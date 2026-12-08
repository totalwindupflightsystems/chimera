import importlib
import sys
from pathlib import Path

root = Path.cwd()
sys.path.insert(0, str(root / 'src'))
chimera = importlib.import_module('chimera')
CategorySelector = importlib.import_module('chimera.selector').CategorySelector
ModelEntry = importlib.import_module('chimera.config').ModelEntry
print('import:', chimera.__file__)
assert str(root) in chimera.__file__
a = ModelEntry(provider='example', categories={'code': 0.88})
b = ModelEntry(provider='example', categories={'code': 88})
s = CategorySelector({'fractional': a, 'integer': b})
print('task=python')
print('scores=', s.score('python'))
print('rank=', s.select('python', count=2))
