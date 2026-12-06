import pathlib, os, subprocess, json, platform, shutil

root=pathlib.Path(__file__).resolve().parents[1]
task=root/'.test'
expected=os.environ['SMS_EXPECT_ARCH']
environment=os.environ.copy()
environment.update(GH_CONFIG_DIR=str(task/'gh-config'), XDG_CONFIG_HOME=str(task/'config'), XDG_DATA_HOME=str(task/'data'))
environment.pop('SOCIALMEDIASCRAPER_GH_CACHE',None)
default_root=pathlib.Path(os.environ['RUNNER_TEMP'])/'cli-native-default-cache'
environment['XDG_CACHE_HOME']=str(default_root)
checks=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    checks.append(name)
def call(args,env=environment):
    r=subprocess.run(args,env=env,text=True,capture_output=True,timeout=120)
    if r.returncode:raise AssertionError(str(args)+r.stderr)
    return r.stdout
identity=json.loads(call(['node','-p','JSON.stringify({platform:process.platform,arch:process.arch,node:process.version})']))
check('actual native Node architecture matches standard runner matrix',identity['platform']=='linux' and identity['arch']==expected)
check('native kernel architecture agrees',platform.machine()=={'x64':'x86_64','arm64':'aarch64'}[expected])
check('default cache starts absent',not default_root.exists())
response=json.loads(call(['gh','socialmediascraper','setup']))
check('actual native CLI default-cache setup is local-only',response['request_sent'] is False)
cache=default_root/'socialmediascraper-gh'/('0.1.1-linux-'+expected)
check('actual default cache uses native architecture key',cache.is_dir())
launchers=[p for p in task.rglob('gh-socialmediascraper') if p.is_file() and (p.parent/'lib/cache.cjs').is_file()]
check('exactly one real installed extension',len(launchers)==1)
code='require('+json.dumps(str(launchers[0].parent/'lib/cache.cjs'))+').verify('+json.dumps(str(cache))+'); console.log("DEFAULT_CACHE_INTEGRITY_OK")'
check('default cache passes all original fixed source/dependency/notice guards','DEFAULT_CACHE_INTEGRITY_OK' in call(['node','-e',code]))
native=[]
for f in cache.rglob('*'):
    if f.is_file():
        with f.open('rb') as h:magic=h.read(4)
        if magic==b'\x7fELF' or magic in [b'\xfe\xed\xfa\xce',b'\xfe\xed\xfa\xcf',b'\xcf\xfa\xed\xfe'] or f.suffix.lower() in ['.node','.so','.dll','.dylib']:
            native.append(str(f.relative_to(cache)))
check('unchanged client bundle contains no architecture-specific native binaries',not native)
# Synthetic negative guards only, never presented as native OS/CPU validation.
js=r'''
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert');
const source=fs.readFileSync(process.argv[1],'utf8');
const config=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
(async()=>{
 for(const [platform,arch,node] of [['darwin','arm64','22.23.5'],['win32','x64','22.23.5'],['linux','ia32','22.23.5'],['linux','arm64','19.9.0']]){
  const touched=[];const context={module:{exports:{}},process:{platform,arch,versions:{node},env:{XDG_CACHE_HOME:'/unused-synthetic-negative-cache'}},require:n=>n==='node:fs'?new Proxy({}, {get:(_,k)=>()=>{touched.push(k);throw Error('UNEXPECTED_FS')}}):n==='./__socialmediascraper_package.json'?config:require(n)};
  vm.runInNewContext(source,context);
  let message='';try{await context.module.exports.setup()}catch(e){message=e.message}
  assert(message.includes('Requires Linux x64 or arm64 and Node >=20'));
  assert.equal(touched.length,0);
 }
 console.log('UNSUPPORTED_SYNTHETIC_GUARDS_OK');
})().catch(e=>{console.error(e);process.exit(1)});
'''
check('simulated unsupported platform/CPU/old-Node guards reject before filesystem mutation','UNSUPPORTED_SYNTHETIC_GUARDS_OK' in call(['node','-e',js,str(root/'lib/cache.cjs'),str(root/'lib/__socialmediascraper_package.json')]))
shutil.rmtree(default_root)
check('only extra task-owned default cache removed',not default_root.exists() and (task/'cache/launcher.cjs').exists())
print('GH_EXTENSION_NATIVE_ARCH '+json.dumps({'checks':checks,'identity':identity,'kernelMachine':platform.machine(),'expectedArchitecture':expected,'runnerArchitecture':os.environ.get('RUNNER_ARCH'),'nativePositiveValidation':True,'syntheticNegativeCases':4,'originalFixedArchiveUnchanged':True,'newSdkOrRelease':False,'providerCalls':0,'modelCalls':0,'paidCalls':0,'browserCalls':0}))
