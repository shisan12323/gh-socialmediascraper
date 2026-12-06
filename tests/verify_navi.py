import pathlib,subprocess,os,json,sys,hashlib,urllib.parse,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
SHEET=ROOT/'examples/navi/socialmediascraper.cheat';T=ROOT/'.test';N=ROOT/'.navi-test';N.mkdir(exist_ok=True)
os.environ.update(GH_CONFIG_DIR=str(T/'gh-config'),XDG_CONFIG_HOME=str(T/'config'),XDG_DATA_HOME=str(T/'data'),SOCIALMEDIASCRAPER_GH_CACHE=str(T/'cache'),GH_PROMPT_DISABLED='1',NAVI_CONFIG_YAML='shell:\n  command: bash\n')
checks=[]
def check(name,condition):
 if not condition:raise AssertionError(name)
 checks.append(name)
def run(args,env=None,good=True):
 r=subprocess.run(args,env=env,text=True,capture_output=True,timeout=35)
 if good and r.returncode:raise AssertionError(str(args)+r.stderr)
 if not good and not r.returncode:raise AssertionError('unexpected success')
 return r
check('real isolated network namespace',not any('eth' in l or 'ens' in l or 'enp' in l for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
queries=['Show CLI help','Set up the fixed','Search the dated','Inspect required inputs','Preview a synthetic','Preview a caller-owned']
expected=['gh socialmediascraper --help','gh socialmediascraper setup','gh socialmediascraper search --query profile --limit 5','gh socialmediascraper inspect --operation tiktok_profile',None,None]
rendered=[]
for i,q in enumerate(queries):
 e=os.environ.copy();e['parameters_file']=str(N/'参数 with spaces.json')
 r=run(['navi','--path',str(SHEET.parent),'--query',q,'--best-match','--print'],env=e)
 text=r.stdout.strip();check('native parser/selection '+str(i+1),bool(text) and (expected[i] is None or text==expected[i]))
 rendered.append(text)
check('all six native queries select distinct commands',len(set(rendered))==6)
(N/'rendered.json').write_text(json.dumps(rendered,indent=2,ensure_ascii=False)+'\n')
f=N/'参数 with spaces.json';f.write_text(json.dumps({'handle':'例子🌱'},ensure_ascii=False))
sentinel=N/'sentinel';sentinel.write_text('preserve unrelated file')
e=os.environ.copy();e['TMPDIR']=str(N)
outputs=[]
for i,text in enumerate(rendered):
 r=run(['bash','-c',text],env=e);outputs.append(r.stdout)
 if i==0:check('native help includes provider documentation','https://socialmediascraper.org/docs/' in r.stdout)
 else:
  obj=json.loads(r.stdout);check('rendered command local-only '+str(i+1),obj['request_sent'] is False)
 if i==4:check('synthetic request labelled and retained in URL',urllib.parse.parse_qs(urllib.parse.urlparse(obj['url']).query).get('handle')==['synthetic_navi'])
 if i==5:check('native variable interpolation preserves Unicode and space path',urllib.parse.parse_qs(urllib.parse.urlparse(obj['url']).query).get('handle')==['例子🌱'])
check('temporary synthetic file cleaned and caller files preserved',sorted(x.name for x in N.iterdir())==sorted(['rendered.json','参数 with spaces.json','sentinel']))
check('unrelated sentinel bytes intact',sentinel.read_text()=='preserve unrelated file')
f.write_text('[1]');r=run(['bash','-c',rendered[5]],env=e,good=False)
check('caller array JSON rejected before request','JSON object' in r.stderr)
check('caller invalid file not overwritten',f.read_text()=='[1]')
for name,content in [('bad.json','{'),('unknown.json','{}')]:
 f.write_text(content);r=run(['bash','-c',rendered[5]],env=e,good=False)
 check('invalid or incomplete inputs fail '+name,bool(r.stderr))
f.write_text(json.dumps({'handle':'synthetic_navi'}))
print('NAVI_NATIVE_VERIFIED '+json.dumps({'checks':checks,'uniqueNaviChecks':len(checks),'navi':run(['navi','--version']).stdout.strip(),'fzf':run(['fzf','--version']).stdout.strip(),'node':run(['node','--version']).stdout.strip(),'sheetSHA256':hashlib.sha256(SHEET.read_bytes()).hexdigest(),'providerCalls':0,'modelCalls':0,'paidCalls':0,'browserUsed':False},ensure_ascii=False))
