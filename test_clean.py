import os,tempfile,subprocess
from pathlib import Path
with tempfile.TemporaryDirectory() as t:
 p=Path(t)
 fake=p/'codex'
 fake.write_text("""#!/usr/bin/python3
import sys,os
from pathlib import Path
a=sys.argv[1:]
h=Path(os.environ['CODEX_HOME'])
assert not os.getenv('SECRET') and not os.getenv('OPENAI_API_KEY')
assert Path.cwd().name=='work'
if a==['--version']: print('fake')
elif a==['exec','--help']: print('--ephemeral --ignore-user-config --ignore-rules --skip-git-repo-check --sandbox')
elif a[0]=='login': (h/'auth.json').write_text('mock')
else:
 assert (h/'auth.json').read_text() in ('mock','new','existing')
 assert not (h/'config.toml').exists()
 assert 'read-only' in a and 'features.hooks=false' in a and 'skills.bundled.enabled=false' in a
 assert sys.stdin.read().endswith('TEST')
 if (Path(__file__).parent/'race').exists():
    (Path(__file__).parent/'custom/auth.json').write_text('parallel')
 (h/'auth.json').write_text('new')
 print(h)
 sys.exit(7)
""")
 fake.chmod(0o700)
 def run(*args,code=0,**env):
    r=subprocess.run(['/usr/bin/python3','-IS','-c',"""import os,runpy,sys
orig=os.path.lexists
os.path.lexists=lambda p: False if str(p) in ('/etc/codex/config.toml','/etc/codex/requirements.toml') else orig(p)
sys.argv.pop(0);runpy.run_path(sys.argv[0],run_name='__main__')""",str(Path.cwd()/'codex-clean'),'--codex',str(fake),*args],env=dict(HOME=t,**env,SECRET='abc',OPENAI_API_KEY='api'),input='TEST',capture_output=True,text=True,cwd=t)
    assert r.returncode==code,(r.stdout,r.stderr)
    if code==7: assert not Path(r.stdout.strip()).exists()
 run('--check');run('TEST',code=1);run('--login','--device-auth');run('TEST','--path','.',code=7);run('-',code=7)
 assert (p/'.local/state/codex-clean/auth.json').read_text()=='new'
 run('--dangerously-bypass-approvals-and-sandbox',code=2)
 for folder,env in [('.codex',{}),('custom',{'CODEX_HOME':str(p/'custom')})]:
    base=p/folder
    base.mkdir()
    (base/'config.toml').write_text('ignored')
    auth=base/'auth.json'
    auth.write_text('existing')
    auth.chmod(0o600)
    run('TEST',code=7,**env)
    assert auth.read_text()=='new' and auth.stat().st_mode & 0o777==0o600
    auth.chmod(0o644)
    run('TEST',code=1,**env)
 auth.chmod(0o600)
 auth.write_text('existing')
 (p/'race').touch()
 run('TEST',code=1,**env)
 assert auth.read_text()=='parallel'
 print('OK')
