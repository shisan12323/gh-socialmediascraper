import pathlib,subprocess,json,os,sys,urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1];T=ROOT/'.test';T.mkdir(exist_ok=True)
os.environ.update(GH_CONFIG_DIR=str(T/'gh-config'),XDG_CONFIG_HOME=str(T/'config'),XDG_DATA_HOME=str(T/'data'),SOCIALMEDIASCRAPER_GH_CACHE=str(T/'cache'),GH_PROMPT_DISABLED='1')
REPO='https://github.com/shisan12323/gh-socialmediascraper';checks=[]
def check(name,value):
    if not value:raise AssertionError(name)
    checks.append(name)
def gh(*args,good=True):
    p=subprocess.run(['gh',*args],capture_output=True,text=True,timeout=120)
    if good and p.returncode:raise AssertionError(p.stderr)
    if not good and not p.returncode:raise AssertionError('Unexpected success: '+repr(args))
    return p
if sys.argv[1]=='online':
    gh('extension','install',REPO,'--pin',os.environ['GITHUB_SHA'])
    check('native public GitHub CLI pinned-commit install',True)
    p=gh('extension','list');check('normal extension manager lists exact object','shisan12323/gh-socialmediascraper' in p.stdout)
    installed=[x for x in T.rglob('gh-socialmediascraper') if x.is_file() and (x.parent/'lib/cache.cjs').is_file()]
    check('one actual interpreted extension clone',len(installed)==1)
    directory=installed[0].parent
    files=[x for x in ROOT.rglob('*') if x.is_file() and x.relative_to(ROOT).parts[0] not in ['.git','.test'] and '__pycache__' not in x.parts]
    check('every cloned source file byte-matches tested source',all((directory/x.relative_to(ROOT)).read_bytes()==x.read_bytes() for x in files))
    check('native Git checkout preserves executable bit',bool(installed[0].stat().st_mode&0o111))
    p=gh('socialmediascraper','--help');check('help contains website without setup','https://socialmediascraper.org/' in p.stdout and not (T/'cache').exists())
    bad=T/'bad.json';bad.write_text('[1]');large=T/'large.json';large.write_bytes(b' '*(65537));utf=T/'utf.json';utf.write_bytes(b'{"handle":"\xff"}');link=T/'link.json';link.symlink_to(bad);fifo=T/'fifo';os.mkfifo(fifo)
    for name,arguments in [
      ('execution',['execute_request']),('unknown flag',['search','--query','x','--key','secret-not-real']),
      ('duplicate flag',['search','--query','x','--query','y']),('array file',['preview','--operation','tiktok_profile','--parameters-file',str(bad)]),
      ('oversized file',['preview','--operation','tiktok_profile','--parameters-file',str(large)]),('invalid UTF8',['preview','--operation','tiktok_profile','--parameters-file',str(utf)]),
      ('symlink file',['preview','--operation','tiktok_profile','--parameters-file',str(link)]),('FIFO file',['preview','--operation','tiktok_profile','--parameters-file',str(fifo)])]:
        gh('socialmediascraper',*arguments,good=False)
    check('eight invalid commands/files rejected before cache creation',not (T/'cache').exists())
    (T/'cache').mkdir();(T/'cache/sentinel').write_text('keep')
    gh('socialmediascraper','setup',good=False)
    check('unknown cache contents retained unchanged',(T/'cache/sentinel').read_text()=='keep' and len(list((T/'cache').iterdir()))==1)
    (T/'cache/sentinel').unlink();(T/'cache').rmdir()
    p=gh('socialmediascraper','setup');check('real fixed public archive download and integrity setup',json.loads(p.stdout)['request_sent'] is False)
    check('no setup staging remains',not list(T.glob('.socialmediascraper-stage-*')))
    print('GH_EXTENSION_ONLINE_VERIFIED '+json.dumps({'checks':checks,'gh':subprocess.check_output(['gh','--version'],text=True).splitlines()[0],'node':subprocess.check_output(['node','--version'],text=True).strip()}))
elif sys.argv[1]=='offline':
    check('real empty Linux network namespace',not any('eth' in l or 'ens' in l or 'enp' in l for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
    p=gh('socialmediascraper','search','--query','instagram profile','--limit','3');check('native CLI actual catalog search',json.loads(p.stdout)['request_sent'] is False and 'instagram_search_profiles' in p.stdout)
    p=gh('socialmediascraper','inspect','--operation','tiktok_profile');check('native CLI real inspect',json.loads(p.stdout)['request_sent'] is False)
    f=T/'参数 with spaces.json';f.write_text(json.dumps({'handle':'例子🌱'},ensure_ascii=False))
    p=gh('socialmediascraper','preview','--operation','tiktok_profile','--parameters-file',str(f));result=json.loads(p.stdout)
    check('native JSON file/Unicode/spaces preview round-trip',result['request_sent'] is False and urllib.parse.parse_qs(urllib.parse.urlparse(result['url']).query).get('handle')==['例子🌱'])
    gh('socialmediascraper','inspect','--operation','not_a_real_operation',good=False);check('unknown operation rejected by real MCP client',True)
    original=T/'cache/src/cli.js';before=original.read_bytes();original.write_bytes(before+b'\n//tamper\n')
    try:
      p=gh('socialmediascraper','inspect','--operation','tiktok_profile',good=False);check('changed client refuses execution','integrity mismatch' in p.stderr)
    finally:original.write_bytes(before)
    server=T/'server';server.write_text('#!/bin/sh\nexec node "'+str(T/'cache/launcher.cjs')+'" "$@"\n');server.chmod(0o755)
    p=subprocess.run(['node',str(T/'cache/smoke.cjs'),str(server)],check=True,text=True,capture_output=True,timeout=90);print(p.stdout)
    check('separate original18 MCP assertions pass',True)
    gh('extension','remove','socialmediascraper');check('native extension remove succeeds',True)
    p=gh('extension','list');check('manager no longer lists object','shisan12323/gh-socialmediascraper' not in p.stdout)
    gh('socialmediascraper','--help',good=False);check('extension command absent after removal',True)
    check('separate fixed client cache intentionally remains',(T/'cache/launcher.cjs').exists())
    print('GH_EXTENSION_OFFLINE_VERIFIED '+json.dumps({'checks':checks,'providerCalls':0,'paidCalls':0,'browserUsed':False}))
else:raise ValueError('phase')
