import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
for c in sys.argv[1:]:
    u = rg.tool('desc', 'list_commands', filter=c, fields=['id', 'params'])
    d = u['data']; cs = d['commands'] if isinstance(d, dict) else d
    for x in cs:
        if x['id'] == c: print(x['id'], '|', x.get('params')); print()
