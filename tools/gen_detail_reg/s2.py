"""REG 2단계(읽기): 명령 목록(occurrence·component·joint), 볼트·브래킷 occurrence, 리지드 묶음, L_5·L_6이 잡는 관"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg
from rg import C, ex, tool
for pre in ('occurrence.', 'component.', 'joint.', 'inspect.', 'solid.remove', 'solid.chamfer', 'timeline.', 'document.'):
    u = tool('cmds', 'list_commands', prefix=pre, fields=['id', 'params'])
    d = u['data']; cs = d['commands'] if isinstance(d, dict) else d
    for c in cs: print(c['id'], '|', str(c.get('params'))[:230])
