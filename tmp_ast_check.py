import ast
from pathlib import Path

p = Path('dashboard.py')
code = p.read_text(encoding='utf-8')
try:
    ast.parse(code, 'dashboard.py', 'exec')
    print('ast parse ok')
except Exception as e:
    print('parse error:', type(e).__name__, e)
