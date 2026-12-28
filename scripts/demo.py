"""Offline integration test. No model invocation, network or user repository."""
import os, subprocess, sys, tempfile
from pathlib import Path
script=Path(__file__).resolve().with_name('review.py')
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    env=dict(os.environ, HOME=tmp, PATH=tmp+os.pathsep+os.environ['PATH'])
    subprocess.run(['git','init','-q'],cwd=root,env=env,check=True)
    fake=root/'codex'
    fake.write_text('#!'+sys.executable+'\n'+"""
import uuid, json, sys
from pathlib import Path
args=sys.argv
assert args[args.index('--sandbox')+1]=='read-only' and '--ephemeral' not in args
assert args.count('--effort') == 1
assert args[args.index('--effort')+1] == ('medium' if 'resume' in args else 'high')
phase=sys.stdin.read()
sid=args[args.index('resume')+1] if 'resume' in args else str(uuid.uuid4())
with open('events','a') as f: print(sid,file=f)
print(json.dumps(dict(type='thread.started',thread_id=sid)))
print(json.dumps(dict(type='turn.completed')))
verdict='APPROVE' if 'resume' in args else 'NEEDS_CHANGES'
if 'malformed' in phase: verdict='APPROVE'
else: verdict+='\\n模拟审查依据'
Path(args[args.index('--output-last-message')+1]).write_text(verdict)
""")
    fake.chmod(0o700)
    def check(stage,expected,again=False,test='true',task='demo'):
        args=[sys.executable,str(script),stage,'--task',task,'--model','mock']
        if again: args+=['--again']
        if stage=='code': args+=['--check',test]
        r=subprocess.run(args,cwd=root,env=env,input=task,text=True,capture_output=True)
        if r.returncode!=expected: raise RuntimeError(str(args)+r.stderr+r.stdout)
    check('design',2)
    check('design',1)
    check('design',0,True)
    check('code',1,test='false')
    check('code',2)
    check('code',0,True)
    check('code',1,True)
    check('design',3,task='malformed')
    a,b,c,d,e=(root/'events').read_text().splitlines()
    if not (a==b and c==d and len({a,c,e})==3): raise RuntimeError('会话错误')
    print('离线模拟通过：方案 A → A、代码 B → B 均为首审 High、复审 Medium，测试失败不派发，重复调用和超限复审被拦截，空结论不通过。')
