import pathlib,subprocess,os,json,hashlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1];T=pathlib.Path(os.environ['RUNNER_TEMP'])/'argc-repro';T.mkdir(exist_ok=True);A=pathlib.Path(os.environ['RUNNER_TEMP'])/'argc-upstream'
os.environ.update(GH_CONFIG_DIR=str(T/'gh-config'),XDG_CONFIG_HOME=str(T/'config'),XDG_DATA_HOME=str(T/'data'),SOCIALMEDIASCRAPER_GH_CACHE=str(T/'never-created-client-cache'),GH_PROMPT_DISABLED='1',GH_NO_UPDATE_NOTIFIER='1',GH_NO_EXTENSION_UPDATE_NOTIFIER='1',ARGC_COMPLETIONS_ROOT=str(A))
checks=[]
def check(n,v):
 if not v:raise AssertionError(n)
 checks.append(n)
def run(args,good=True):
 p=subprocess.run(args,capture_output=True,text=True,timeout=65)
 if good and p.returncode:raise AssertionError(str(args)+p.stderr)
 return p
if sys.argv[1]=='online':
 p=run(['gh','extension','install','https://github.com/shisan12323/gh-socialmediascraper','--pin','3e1331f3d419cdaed28142347daa09a1ebb8b66a']);check('real pinned native GH extension install',True)
 check('normal extension list contains actual object','shisan12323/gh-socialmediascraper' in run(['gh','extension','list']).stdout)
 p=run(['gh','socialmediascraper','--help']);check('real help includes docs without SDK download','https://socialmediascraper.org/docs/' in p.stdout and not (T/'never-created-client-cache').exists())
 print('ARGC_REPRO_SETUP '+json.dumps({'checks':checks,'gh':run(['gh','--version']).stdout.splitlines()[0],'node':run(['node','--version']).stdout.strip()}))
elif sys.argv[1]=='offline':
 check('real isolated network namespace',not any('eth' in l or 'ens' in l or 'enp' in l for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
 launcher=[x for x in (T/'data').rglob('gh-socialmediascraper') if x.is_file() and (x.parent/'lib/cache.cjs').is_file()];check('one actual installed source clone',len(launcher)==1);f=launcher[0];old=f.read_bytes();sentinel=T/'extension-was-executed';f.write_text('#!/bin/sh\nprintf attempted > "'+str(sentinel)+'"\nexit 99\n')
 ghfile=A/'completions/gh.sh';bridge=A/'bridges/cobra.sh';before={str(x.relative_to(A)):hashlib.sha256(x.read_bytes()).hexdigest() for x in [ghfile,bridge]}
 try:
  pre=run(['bash',str(A/'skills/argc-completions-generate/scripts/preflight.sh'),'gh']);check('native preflight resolves read-only Cobra bridge','completion_bridge=cobra' in pre.stdout)
  verify=run(['bash',str(A/'skills/argc-completions-generate/scripts/verify-completion.sh'),str(ghfile)]);check('author native verifier passes unchanged bridge','PASS' in verify.stdout)
  core=run(['gh','__complete','issue','view','--']);check('native GH core static flag completion works','--comments' in core.stdout)
  core_argc=run(['argc','--argc-compgen','generic',str(ghfile),'gh','issue','view','--']);check('actual Argc original bridge core completion works','--comments' in core_argc.stdout)
  native=run(['gh','__complete','socialmediascraper','inspect','--operation','']);argc=run(['argc','--argc-compgen','generic',str(ghfile),'gh','socialmediascraper','inspect','--operation',''])
  check('native GH lacks dated operation candidates','tiktok_profile' not in native.stdout)
  check('original Argc bridge lacks dated operation candidates','tiktok_profile' not in argc.stdout)
  prefix=run(['argc','--argc-compgen','generic',str(ghfile),'gh','socialmediascraper','inspect','--operation','tiktok_pro'])
  check('specific extension operation prefix is not completed','tiktok_profile' not in prefix.stdout)
  check('metadata completion does not execute installed extension',not sentinel.exists())
  check('no fixed SDK cache downloaded or created',not (T/'never-created-client-cache').exists())
  after={str(x.relative_to(A)):hashlib.sha256(x.read_bytes()).hexdigest() for x in [ghfile,bridge]};check('original generated completion and bridge byte-identical',before==after)
  print('ARGC_NATIVE_ROUTE_REPRODUCED '+json.dumps({'checks':checks,'nativeGhOutput':native.stdout,'argcOriginalOutput':argc.stdout,'argcPrefixOutput':prefix.stdout,'coreGhHasComments':True,'coreArgcHasComments':True,'bridgeHashes':after,'argc':run(['argc','--argc-version']).stdout.strip(),'authorVerifyPassed':True,'targetExtensionCompletionSupported':False,'extensionWasExecuted':False,'sdkBundleDownloaded':False,'providerCalls':0,'modelCalls':0,'paidCalls':0,'browserUsed':False},ensure_ascii=False))
 finally:f.write_bytes(old)
 run(['gh','extension','remove','socialmediascraper']);check('normal native test extension removed','shisan12323/gh-socialmediascraper' not in run(['gh','extension','list']).stdout)
 print('ARGC_REPRO_CLEANUP '+json.dumps({'checks':checks,'onlyTestExtensionRemoved':True,'clientCacheAbsent':not (T/'never-created-client-cache').exists()}))
else:raise ValueError('phase')
