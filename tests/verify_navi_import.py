import pathlib,subprocess,os,json,hashlib,sys
P=pathlib.Path(os.environ['RUNNER_TEMP'])/'navi-import-qa'
P.mkdir(exist_ok=True)
phase=sys.argv[1]; checks=[]
def check(n,c):
 if not c: raise AssertionError(n)
 checks.append(n)
def run(a):
 r=subprocess.run(a,text=True,capture_output=True,timeout=90)
 if r.returncode: raise AssertionError(str(a)+r.stderr)
 return r
os.environ.update(XDG_DATA_HOME=str(P/'data'),XDG_CONFIG_HOME=str(P/'config'),TMPDIR=str(P/'tmp'),NAVI_CONFIG_YAML='shell:\n  command: bash\n')
(P/'tmp').mkdir(exist_ok=True);(P/'bin').mkdir(exist_ok=True)
sentinel=P/'unexpected-execution'
gh=P/'bin/gh';gh.write_text('#!/bin/sh\necho executed >> "'+str(sentinel)+'"\nexit 93\n');gh.chmod(0o755)
os.environ['PATH']=str(P/'bin')+':'+os.environ['PATH']
queries=['Show CLI help','Set up the fixed','Search the dated','Inspect required inputs','Preview a synthetic','Preview a caller-owned']
if phase=='import':
 os.environ['FZF_DEFAULT_OPTS']='--filter Yes'
 r=run(['navi','--print','--best-match','--query',queries[0],'repo','add','https://github.com/shisan12323/gh-socialmediascraper'])
 check('normal public repo add returns help preview',r.stdout.strip()=='gh socialmediascraper --help')
 check('native import reports success','imported successfully' in r.stderr)
 (P/'import-stderr.txt').write_text(r.stderr)
else:
 check('actual network namespace has no external interface',not any(x.strip().split(':')[0]!='lo' for x in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
files=list((P/'data').rglob('*.cheat'))
check('exactly one sheet imported',len(files)==1)
check('source bytes match fixed tested sheet',hashlib.sha256(files[0].read_bytes()).hexdigest()=='3f563f14bc21eb8a251c71093301952ef7cc53ac548c4ed16bb9ccc4384744b6')
if phase!='import':
 outputs=[]
 for i,q in enumerate(queries):
  os.environ['parameters_file']=str(P/'参数 with spaces.json')
  r=run(['navi','--query',q,'--best-match','--print']);s=r.stdout.strip();outputs.append(s)
  check('default discovery selection '+str(i+1),s.startswith('gh socialmediascraper') if i!=4 else 'synthetic_navi' in s)
 check('six distinct default-discovered plans',len(set(outputs))==6)
 check('caller parameter path preserves Unicode and spaces',str(P/'参数 with spaces.json') in outputs[5])
check('no selected command executed',not sentinel.exists())
print('NAVI_IMPORT_QA '+json.dumps({'phase':phase,'checks':checks,'sheetSHA256':hashlib.sha256(files[0].read_bytes()).hexdigest(),'importedRelativePath':str(files[0].relative_to(P)),'paidCalls':0,'providerCalls':0,'modelCalls':0,'noCommandExecution':True},ensure_ascii=False))
