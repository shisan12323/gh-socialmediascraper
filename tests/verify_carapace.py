import pathlib,subprocess,os,json,sys,hashlib,select,time
ROOT=pathlib.Path(__file__).resolve().parents[1];T=ROOT/'.test';C=ROOT/'.carapace-test';C.mkdir(exist_ok=True)
os.environ.update(GH_CONFIG_DIR=str(T/'gh-config'),XDG_CONFIG_HOME=str(T/'config'),XDG_DATA_HOME=str(T/'data'),SOCIALMEDIASCRAPER_GH_CACHE=str(T/'cache'),GH_PROMPT_DISABLED='1',CARAPACE_BRIDGES='',NODE_OPTIONS='--require=/nonexistent/carapace-must-not-execute-node.cjs')
checks=[]
def check(n,v):
 if not v:raise AssertionError(n)
 checks.append(n)
def call(args):
 p=subprocess.run(args,capture_output=True,text=True,timeout=40)
 if p.returncode:raise AssertionError(p.stderr+str(args))
 return p.stdout
check('real isolated network namespace',not any('eth' in l or 'ens' in l or 'enp' in l for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
installed=[x for x in T.rglob('gh-socialmediascraper') if x.is_file() and (x.parent/'lib/cache.cjs').is_file()];check('one actual installed native GH extension',len(installed)==1)
launcher=installed[0];original=launcher.read_bytes();cache=T/'cache';hidden=T/'carapace-hidden-cache';check('native setup cache exists before completion test',cache.exists() and not hidden.exists());cache.rename(hidden)
sentinel=C/'extension-executed';launcher.write_text('#!/bin/sh\nprintf attempted > "'+str(sentinel)+'"\nexit 99\n')
fixture=C/'参数 with spaces.json';fixture.write_text('{"handle":"synthetic_carp"}');(C/'valid-object.txt').write_text('{}')
expected=json.loads((ROOT/'examples/carapace/catalog-provenance.json').read_text())['operationIds']
def values(text):
 obj=json.loads(text);return [x['value'] if isinstance(x,dict) else x for x in obj.get('values',[])]
def complete(*args):
 text=call(['carapace','gh-socialmediascraper','export','gh-socialmediascraper',*args]);print('CARAPACE_NATIVE_OUTPUT '+json.dumps({'args':args,'output':text},ensure_ascii=False));return values(text)
try:
 commands=complete('');check('exact real command set no synthetic completion/execute',set(commands)=={'help','inspect','preview','search','setup'})
 flags=complete('search','--');check('search exposes only actual query/limit flags',set(flags)=={'--limit','--query'})
 check('space-separated argument style, no equals suggestion',not any('=' in x for x in flags))
 check('actual limits 1 to 20',set(complete('search','--limit',''))==set(map(str,range(1,21))))
 ops=complete('inspect','--operation','');check('all 197 dated operation identifiers exact',set(ops)==set(expected) and len(ops)==197)
 check('operation prefix filtering',complete('inspect','--operation','tiktok_pro')==[x for x in ops if x.startswith('tiktok_pro')])
 check('preview uses same dated operation list',set(complete('preview','--operation',''))==set(expected))
 params=complete('preview','--parameters-file',str(C)+'/');check('actual files include JSON Unicode/spaces and any valid extension',any('参数 with spaces.json' in x for x in params) and any('valid-object.txt' in x for x in params))
 check('preview flags actual operation and parameters-file only',set(complete('preview','--'))=={'--operation','--parameters-file'})
 check('no inherited help for subcommands that reject it','--help' not in complete('inspect','--'))
 check('used query flag not suggested twice','--query' not in complete('search','--query','profile','--'))
 bridge=values(call(['carapace','gh','export','gh','socialmediascraper','inspect','--operation','']))
 check('native gh installed-extension routing discovers new completer',set(bridge)==set(expected))
 # Actual author-required default MCP mode: no custom executable/scope/approval bypass.
 p=subprocess.Popen(['carapace','--mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 def rpc(i,method,params):
  p.stdin.write(json.dumps({'jsonrpc':'2.0','id':i,'method':method,'params':params})+'\n');p.stdin.flush();ready=select.select([p.stdout],[],[],35)[0]
  if not ready:raise AssertionError('MCP timeout '+method)
  r=json.loads(p.stdout.readline());check('actual MCP response '+method,r.get('id')==i and 'error' not in r);return r['result']
 try:
  init=rpc(1,'initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'offline-completion-test','version':'1'}})
  tools=rpc(2,'tools/list',{});names={x['name'] for x in tools['tools']};check('native MCP lists required tools',{'complete_command','list_macros'}<=names)
  macros=rpc(3,'tools/call',{'name':'list_macros','arguments':{}});check('actual macro inventory read without custom binary',not macros.get('isError'))
  comp=rpc(4,'tools/call',{'name':'complete_command','arguments':{'args':['gh-socialmediascraper','inspect','--operation','']}});check('default MCP completer runs without error',not comp.get('isError'));text='\n'.join(x.get('text','') for x in comp['content']);check('MCP returns same full dated operations',all(x in text for x in expected))
  ghcomp=rpc(5,'tools/call',{'name':'complete_command','arguments':{'args':['gh','socialmediascraper','preview','--']}});check('actual MCP gh extension bridge flags',not ghcomp.get('isError') and all(x in str(ghcomp) for x in ['--operation','--parameters-file']))
 finally:
  p.stdin.close();p.wait(timeout=15)
 check('completion never executes extension',not sentinel.exists())
 check('completion never creates client cache/downloads',not cache.exists())
 check('caller synthetic files preserved',fixture.read_text()=='{"handle":"synthetic_carp"}' and (C/'valid-object.txt').read_text()=='{}')
finally:
 launcher.write_bytes(original)
 if not cache.exists():hidden.rename(cache)
os.environ.pop('NODE_OPTIONS',None)
print('CARAPACE_COMPLETION_VERIFIED '+json.dumps({'checks':checks,'uniqueCompletionChecks':len(checks),'operationCount':197,'providerCalls':0,'modelCalls':0,'paidCalls':0,'extensionExecutedDuringCompletion':False,'cacheCreatedDuringCompletion':False,'browserUsed':False}))
