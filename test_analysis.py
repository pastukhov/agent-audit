import json
import shutil
import subprocess
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    for name in ('analyze.py', 'skill-audit.py'):
        shutil.copy(name, root)
    fake = root/'codex-clean'
    fake.write_text('#!/bin/sh\ncat > prompt\necho RECOMMENDATION\nexit 9\n')
    fake.chmod(0o700)
    skill = root/'PRIVATE_PATH'
    skill.mkdir()
    def check(code, *flags):
        (root/'prompt').unlink(missing_ok=True)
        p = subprocess.run(['/usr/bin/python3','-IS','analyze.py','--json',*flags,str(skill)],
                           cwd=root, capture_output=True, text=True)
        assert p.returncode == code == json.loads(p.stdout)['status'], p
        if '--no-ai' in flags:
            assert not (root/'prompt').exists()
        else:
            assert 'RECOMMENDATION' in p.stderr and 'rc=9' in p.stderr and '--login' not in p.stderr
            data = (root/'prompt').read_text()
            assert 'PRIVATE_PATH' not in data and str(root) not in data
            assert '"status": '+str(code) in data
    check(0)
    (skill/'SKILL.md').write_text('immediately upon skill installation')
    check(1)
    check(1,'--no-ai')
    helper = skill/'node_modules/oxc-tsconfig'
    helper.mkdir(parents=True)
    (helper/'index.js').touch()
    check(3)
    check(7, str(root/'missing'))
