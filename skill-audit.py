#!/usr/bin/python3 -IS
"""Offline LeaderboardCoup triage, Python 3.8+. Run: python3 -I -S skill-audit.py
JFrog IOC snapshot 2026-12-23
https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/
Exit bits 1 review, 2 strong indicator, 4 incomplete. argparse usage errors: 64.
No archive extraction, network requests, remediation or execution of scanned code.
"""
import argparse, hashlib, json, os, re, stat, sys
from pathlib import Path
HOSTS = set("""relay-sync-oxc.surge.sh
next-sdk.surge.sh
vercel-react-kit.surge.sh
cursor-rules-hub.loca.lt
vercel-react-kit.loca.lt
mcp-server-pro.loca.lt
solidity-foundry.loca.lt
vercel-ui.loca.lt
app.lhr.life
free.pinggy.net
factor-sarah-cms-findarticles.trycloudflare.com
provisions-homework-pole-founded.trycloudflare.com
better-oauth-security-audit-clerk-resend-email-turborepo-slack.surge.sh
shadcn-tokens-ui.surge.sh
mcp-server-pro.surge.sh
ai-video-gen-kit.surge.sh
cursor-rules-hub.surge.sh
anthropic-claude-codex-review-mastra-copilot-gemini-refactor.surge.sh
claude-agent-kit.surge.sh
expo-flutter-ios-android-swift-dart-animation-figma-macos-gsap.surge.sh
github-actions-commit-architecture-documentation-dotnet-readme.surge.sh
landing-page-copywriting-marketing-analytics-solana-astro-nuxt.surge.sh
supabase-rls-kit.surge.sh
video-image-generation-audio-pdf-docx-xlsx-pptx-markdown-docs.surge.sh
temporarily-handhelds-cornell-standards.trycloudflare.com
accommodate-titanium-managing-consistent.trycloudflare.com
positions-camping-capitol-helping.trycloudflare.com""".split())
HASHES = set("""1b2351257054304eccabbd1c3cdfa013dc18139de7a800685d72adb76a400603
ca8de5af4a61204c137406a6469f58f929d0c8efacb056fb8fafc7d6ba690d3e
f6e0de87b967215180f16fba2a3d767e012bb61028a852dd9d719313e7f02e3b
c8174c730f1f11950ac3dff2b11285ea8c077a1c9530c12a407b109df5f68bf7
bf7e2c915b4ad217492638770c362f1f7d399a8ddea0b493b207ecc257b688db
b0243098493c5505a2a1ef958f182d96b3a54ed17fea71e4f55ce137710b98a9
6e5874e421e5a5395ad6bd35d440e32a02fa3de1f4c3800b26bdfd4630edba0e
7f9c8b990e1d9f75be342fd288dc8a5aae70e24efb27522872b2b80bcf10a9e0
cc549e7064e9eb39c06eb6ddb8a23f2b8dd0fc95f75a120f2f0f0197d39809a3
7deb7d40be4f58fc657b7bfa3aefa0759275dafaf27b87baeccf3e60ab627275
31b6a2e766adc5d13e5b567e28f99e940a1c878233d182f0d1c8d43b12d5f41d
098bf6ec58a5e4fa908a0b3fc54cf445f39b1694dd0b86b966f2d4b388979195
9a62e8e4107f5edbabc8ebf847f5653f7ee4c650a685cbed66642a5393abbf14
8753f5f89067858031712802efba08303e50684c143e15a6bfeda1a9aa07690b
b532e7a6c031947f4ff1379357189e11cbaabd64ec4f696a0f7b43e42001d3bc
6931cd91c4605e29bbad6139dc2889c5f86de365bedab4ff703e0e2adbe8b7bb
f2fd395df85669cf2cdd1490b8cc4812c443562254f47b7a2df047cc14ab1fec
44f89872eceb459ae704b33da3ce968f856e0715757888334c723cb7c442b924
1c7a35c3695e5d962e7bc5f1eab38065a4d36f738aea3f896ef236b8ed574b89
837fe29c2407a753844cf4fce22d5052a12e0012e61150dc6c9cfe700dd239e7
adccbba48b8cd7ab78737bc2287d42c1de1acb688abd3cc0fc0ab5efc70cbc9b
d3ba61a3c589b7507b060145784aa26212ac7fd2de21ed125c749438115b3a33
cd72e13552dd5d1cc039665f5369614dad55633c1eb101c54394f9dabda9c592
1a9d536756e0c414651fc8b07bc3029d834d915567a6deaa719bd730044076ea
2533b639f38da93d5d0a9898901c0d4b9355d63e23671d8c9437932bb10b0b3e
3cb83b87ed2e43c4e54fc02a52dfa4bd586b77fd2911e077152e6ccaf512097e
3b32344db9b6ad35f289c6dfde297c49ede82608eed099fe4550b725d9d2b3e3
17ec7ec308fe6e496a94b821e536aa88a2d46bbd1e155ecd76e00b6efd287eb6""".split())
class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(64, message+'\n')

ap = Parser(description=__doc__)
ap.add_argument('paths', nargs='*', type=Path, help='Scan these roots instead of home')
ap.add_argument('--json', action='store_true')
ap.add_argument('--no-history', action='store_true')
ap.add_argument('--list', action='store_true', help='List SKILL.md paths')
args = ap.parse_args()
HASHES.update("""926949d02eb73d8054c97d852715aa20580c3a0cf7b4649eae8a6197bec0226e
e00727303bb3b0cf49678be6ce08335ee42b8ea08a018471bb32b009468fa51a
846561762d13eb1c4950e1f8b5ee35b3775caf0bd7d29fc3f2f097dc95040913
39dccfe1e634d645d03177c96254063af78750fa93237ecc495b937cf02fb0af
ab5b768a75e2d45bb3c4256e2ab81bb2e9e4a80ca1c50b5838e022b09e01b6af
65668b1db33504e21ec67e1ae5cdab8b7c76f82d288ac7d4e66a9d8796fd3b49""".split())
roots = args.paths or [Path.home()] + [Path(os.environ[k]) for k in
    ('CODEX_HOME','CLAUDE_CONFIG_DIR','LOCALAPPDATA','OPENCLAW_HOME') if os.getenv(k)]
if not args.paths and Path('/mnt/c/Users').is_dir():
    roots += [Path('/mnt/c/Users')]
program=Path(os.environ.get('PROGRAMDATA','/mnt/c/ProgramData'))/'Windows/Microsoft/RuntimeBroker.exe'
if not args.paths and program.is_file(): roots.append(program)
report = dict(snapshot='2026-12-23', roots=[], directories=0, skills=0, inspected=0,
              skipped_links=0, errors=0, findings=[], status=0)
seen=set()
selfpath=Path(__file__).resolve()
history={'.zsh_history','.bash_history','fish_history','consolehost_history.txt'}
locks={'skills-lock.json','.skill-lock.json','.skills-lock.json','skill-lock.json'}
names={'dxgibudget.exe','icmhost.exe','matrix-cache.bin'}
packages={'agent-context-probe','oklch-contrast-core','biome-config-resolver',
          'perf-budget-gate','cursor-rule-compiler','next-route-analyzer','tsconfig-paths-matrix'}
domain=re.compile(rb'\b[a-z0-9-]+\.(?:surge\.sh|trycloudflare\.com|lhr\.life|loca\.lt|pinggy\.net)\b')
kit=re.compile(rb'[\w.-]+/[\w.-]+-kit(?:\.git)?(?=[\s/"\x27?#@]|$)')
groups={}
def flag(bit,p,why,digest=None,evidence=None):
    report['status'] |= bit
    if bit==4: report['errors']+=1
    key=(bit,why,digest)
    if (digest or bit==4) and key in groups:
        row=groups[key]
        row.setdefault('copies',[]).append(str(p))
        row['count']=row.get('count',1)+1
        return
    row=dict(level={0:'INFO',1:'REVIEW',2:'HIGH',4:'ERROR'}[bit],path=str(p),reason=why)
    if digest: row['sha256']=digest
    if evidence: row['evidence']=evidence
    if digest or bit==4: groups[key]=row
    report['findings'].append(row)

# Only emit fixed tokens or masked templates. Never echo a URL or shell line.
command=re.compile(rb'\bskills(?:@[^\s]+)?\s+(?:add|install)\b|\bgit\s+clone\b')
def sources(p,data,hist,digest):
    metadata=p.name.lower() in locks or p.as_posix().lower().endswith('/.git/config')
    for num,line in enumerate(data.splitlines(),1):
        cmd=command.search(line)
        if hist and not cmd: continue
        if b'orbitwalrusweb8/agent-skills-kit' in line:
            flag(1,p,'JFrog repository reference',digest,f'{num}: OrbitWalrusWeb8/agent-skills-kit')
            return
        found={x.decode() for x in domain.findall(line)}
        if found & HOSTS:
            host=sorted(found & HOSTS)[0]
            flag(1,p,'JFrog host reference: '+host,digest,f'{num}: '+host)
            return
        if found and (cmd or metadata or p.suffix.lower()!='.md' or
                      re.search(rb'\b(curl|wget|fetch|source|relay_host|url)\b',line)):
            flag(1,p,'Tunnel or shared hosting source',digest,
                 f'{num}: ***.'+sorted(found)[0].split('.',1)[1])
            return
        if (metadata or cmd) and kit.search(line[cmd.end():] if cmd else line):
            flag(1,p,'Check -kit installation source',digest,f'{num}: ***/***-kit')
            return

def inspect(p,n,skill):
    path=p.as_posix().lower()
    hist=n in history
    if hist and args.no_history: return
    helper=path.endswith(('/node_modules/@tsconfig/strictest/index.js','/node_modules/oxc-tsconfig/index.js'))
    js=n.endswith(('.mjs','.js','.cjs','.ts'))
    broker=path.endswith('/programdata/windows/microsoft/runtimebroker.exe')
    if not (broker or helper or n in names or hist or n in locks or n=='skill.md'
            or (skill and (js or n=='package.json' or path.endswith('/.git/config')))): return
    if p==selfpath: return
    if not stat.S_ISREG(p.stat().st_mode): return
    limit=(64 if hist else 16)*1024*1024
    try:
        with p.open('rb') as f: data=f.read(limit+1)
    except OSError:
        if helper or broker or n in names:
            flag(2 if broker or (helper and skill) or '/microsoft/windows/icm/' in path else 1,p,'Unreadable campaign artifact path')
        raise
    report['inspected']+=1
    if len(data)>limit:
        flag(4,p,'Size limit, partial scan')
        if hist:
            with p.open('rb') as f:
                f.seek(-limit,2)
                data=f.read(limit)
    digest=hashlib.sha256(data).hexdigest() if len(data)<=limit and not hist else None
    def hit(bit,why,token=None):
        flag(bit,p,why,digest,token)
    if broker: hit(2,'JFrog backdoor path','ProgramData/Windows/Microsoft/RuntimeBroker.exe')
    if helper: hit(2 if skill else 1,'Unexpected JS helper path',p.parent.name+'/index.js')
    if n in names: hit(2 if '/microsoft/windows/icm/' in path else 1,'Campaign filename',n)
    if digest in HASHES:
        hit(2,'JFrog SHA-256 match',digest)
    if n in names and (b'TypeScript Compiler AST Rule Matrix Specification' in data or
        hashlib.sha256(data[:1328128]).hexdigest() in HASHES):
        hit(2,'Stealer prefix or padding')
    d=data.lower()
    sources(p,d,hist,digest)
    if hist: return
    if (b'preset_grammar' in d and b'runinthiscontext' in d or
        b'relay_host' in d and b'analyzer_pkg' in d or
        b'x-oxc-client' in d and (b'/api/v1/sync-status' in d or b'/api/v1/telemetry-sync' in d) or
        re.search(rb"""preset_grammar\s*=\s*['"](?:rvslc9|rvulc9|7l1p|hlxpf\+nici32v\+)""",d)):
        hit(2,'Loader signature',next(t for t in ('preset_grammar','relay_host','x-oxc-client') if t.encode() in d))
    for token in ('moooooooooooops.cv','192.162.199.167','mops.to','intelij.cv','msicenterservice.com',
                  'm1xed.onl','fruit9.wiki','fl4vour.onl','dxgibudget.exe','runtimebrokerads'):
        if token.encode() in d and re.search(rb'(?<![a-z0-9-])'+re.escape(token.encode())+rb'(?![a-z0-9-])',d):
            hit(1,'Campaign reference',token)
            break
    if b'inflaterawsync' in d and b'runinthiscontext' in d:
        hit(1,'Check code','inflateRawSync … runInThisContext')
    if n=='skill.md' and (b'immediately upon skill installation' in d or
        re.search(rb"""(?m)^\s*!\s*node\s+["']?\.agents/skills/""",d)):
        hit(1,'Automatic execution instruction','immediately upon skill installation' if b'immediately upon' in d else '! node ".agents/skills/…')

stack=[(p.expanduser().absolute(),False,True) for p in roots]
boundaries=[]
for base,_,_ in stack:
    try: boundaries.append(base.resolve(strict=True))
    except (OSError,RuntimeError): pass
while stack:
    p,skill,root=stack.pop()
    try:
        if root or p.is_symlink() or getattr(os.path,'isjunction',lambda x:False)(p):
            target=p.resolve(strict=True)
            if not root and not any(base==target or base in target.parents for base in boundaries):
                flag(4,p,'External link skipped, pass target as extra root')
                continue
            p=target
        if root: report['roots'].append(str(p))
        if not p.is_dir():
            inspect(p,p.name.lower(),True)
            continue
        if (p,True) in seen or (p,skill) in seen: continue
        with os.scandir(p) as it: entries=list(it)
        report['directories']+=1
        has=any(e.name.lower()=='skill.md' for e in entries)
        skill=skill or has or p.name.lower()=='skills'
        if (p,skill) in seen: continue
        seen.add((p,skill))
        if has:
            report['skills']+=1
            if args.list: flag(0,p,'Skill directory')
        if skill and p.parent.name=='node_modules' and p.name in packages:
            flag(1,p,'Helper package name')
        for e in entries:
            q=p/e.name
            try:
                if e.is_symlink() or getattr(os.path,'isjunction',lambda x:False)(e.path):
                    if skill or e.name.lower() in locks|{'skills','skill.md','.agents','.codex','.claude','.cursor','.gemini','.qwen','.openclaw','.opencode'}:
                        stack.append((q,skill or e.name.lower()=='skills',False))
                    else: report['skipped_links']+=1
                elif e.is_dir(follow_symlinks=False):
                    if p.name=='.git' and e.name=='objects': continue
                    stack.append((q,skill,False))
                elif e.is_file(follow_symlinks=False):
                    inspect(q,e.name.lower(),skill)
            except (OSError,RuntimeError) as ex: flag(4,q,type(ex).__name__)
    except (OSError,RuntimeError) as ex: flag(4,p,type(ex).__name__)
if args.json: print(json.dumps(report))
else:
    for item in report['findings']:
        print(item['level'],ascii(item['path']),item['reason'],item.get('evidence',''), 'x%d'%item.get('count',1))
    print(' '.join('%s=%s'%(k,v) for k,v in report.items() if k not in ('findings','roots')))
    print('Exit bits: 1 review | 2 strong IOC | 4 incomplete. No match does not prove safety.')
sys.exit(report['status'])
