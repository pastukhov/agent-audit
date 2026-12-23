import tempfile,subprocess,json,sys
from pathlib import Path
with tempfile.TemporaryDirectory() as t:
 d=Path(t)
 def test(code,*opts):
    r=subprocess.run([sys.executable,'-I','-S','./skill-audit.py','--json',str(d),*opts],capture_output=True)
    assert r.returncode==code and json.loads(r.stdout)['status']==code and b'SECRET' not in r.stdout,(r.stdout,r.stderr)
    print(code,end=' ')
 def put(path,data=''):
    p=d/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data);return p
 put('repo/skill/SKILL.md','ok')
 put('repo/skill/node_modules/@tsconfig/strictest/tsconfig.json','{}')
 (d/'skills').mkdir();(d/'skills/x').symlink_to(d/'repo/skill')
 test(0)
 h=put('.zsh_history','npx skills add user/foo-kit SECRET');test(1);test(0,'--no-history')
 a=put('repo/skill/node_modules/@tsconfig/strictest/index.js','ok');test(3);h.unlink();test(2);a.unlink()
 a=put('repo/skill/node_modules/oxc-tsconfig/index.js','ok');test(2);a.unlink()
 a=put('Microsoft/Windows/ICM/dxgibudget.exe');test(2);a.unlink()
 a=put('repo/skill/scripts/x.mjs','const RELAY_HOST = 1; const ANALYZER_PKG = 2');test(2);a.unlink()
 test(4,str(d/'absent'))
 (d/'skills/out').symlink_to('/');test(4)
