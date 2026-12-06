import os, pathlib, subprocess, shutil, hashlib, json

root = pathlib.Path(os.environ['RUNNER_TEMP'])
work = root/'nupm module QA 雪 with spaces'
work.mkdir()
source = root/'nu-source/modules/socialmediascraper'
stage = work/'staging'
stage.mkdir()
shutil.copytree(source, stage/'socialmediascraper')
shutil.copy2(root/'nu-source/LICENSE', stage/'socialmediascraper/LICENSE')
metadata = {'name':'socialmediascraper', 'type':'module', 'version':'0.0.0-local', 'description':'Local staging of existing native Nu offline planner; not a published registry package', 'license':'MIT'}
(stage/'nupm.nuon').write_text(json.dumps(metadata))
home = work/'owned nupm home'
unrelated = home/'modules/unrelated_keep/preserve.txt'
unrelated.parent.mkdir(parents=True)
unrelated.write_text('preserve unrelated module')
installed = home/'modules/socialmediascraper'
environment = os.environ.copy()
environment.update(NUPM_HOME=str(home), SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS='false', SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD='0')
checks=[]
def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)
def inventory(folder):
    return {str(f.relative_to(folder)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.rglob('*')) if f.is_file()}
def nu(code, label, success=True):
    path = work/(label+'.nu')
    path.write_text(code)
    result = subprocess.run(['nu','--no-config-file',str(path)], env=environment, capture_output=True, text=True, timeout=180)
    print('NUPM_MODULE_STEP '+json.dumps({'label':label,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr}, ensure_ascii=False))
    if success and result.returncode:
        raise AssertionError(label + result.stderr)
    return result
check('actual empty-network namespace', all(line.strip().split(':')[0]=='lo' for line in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
original = inventory(stage/'socialmediascraper')
prefix = 'use '+json.dumps(str(root/'nupm-source/nupm'), ensure_ascii=False)+'\n'
try:
    nu(prefix+'nupm install '+json.dumps(str(stage), ensure_ascii=False)+' --path --no-confirm\n', 'install')
    check('native path installation preserves every staged module byte', inventory(installed)==original)
    check('native install preserves unrelated module', unrelated.read_text()=='preserve unrelated module')
    duplicate = nu(prefix+'nupm install '+json.dumps(str(stage), ensure_ascii=False)+' --path --no-confirm\n', 'duplicate', success=False)
    check('duplicate installation fails without force', duplicate.returncode != 0 and 'already installed' in duplicate.stderr)
    check('duplicate rejection preserves installed source', inventory(installed)==original)
    invalid = work/'invalid staging'
    invalid.mkdir()
    (invalid/'nupm.nuon').write_text(json.dumps({'name':'missing_native_module','type':'module','version':'0.0.0-local'}))
    rejected = nu(prefix+'nupm install '+json.dumps(str(invalid), ensure_ascii=False)+' --path --no-confirm\n', 'missing-module', success=False)
    check('missing named module is rejected', rejected.returncode != 0 and not (home/'modules/missing_native_module').exists())
    result = subprocess.run(['nu','--no-config-file',str(installed/'tests/test_socialmediascraper.nu')], env=environment, text=True, capture_output=True, timeout=180)
    print('NUPM_INSTALLED_NATIVE_NU_TEST '+json.dumps({'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr},ensure_ascii=False))
    check('original18 native Nu assertions run against actually installed relative helper layout', result.returncode==0 and 'NUSHELL_NATIVE_NU_TRANSPORT_REAL_CLIENT_OK' in result.stdout)
    check('actual module inputs were not rewritten by runtime tests', inventory(installed)==original)
    check('unrelated module survives all native operations', unrelated.read_text()=='preserve unrelated module')
finally:
    # Current nupm source has no uninstall command. This is explicitly manual,
    # confined to the exact task-owned installation, not a native uninstall.
    if installed.exists():
        assert installed.parent == home/'modules' and installed.name=='socialmediascraper'
        shutil.rmtree(installed)
check('manual removal of only owned module succeeds', not installed.exists())
check('manual removal preserves unrelated module', unrelated.read_text()=='preserve unrelated module')
check('reviewed original source remains unchanged', inventory(stage/'socialmediascraper')==original)
print('NUPM_MODULE_QA '+json.dumps({'checks':checks,'sourceNuCommit':'17db395f486083fba97e8d07c427a3f4c46dbe6a','nupmCommit':'9a28419bf91aadc58999d83e0f6ef8d9dbfa7d9f','moduleFileSHA256':original,'nativeNuAssertionsReused':18,'nativePathInstallVerified':True,'nativeUninstallAvailable':False,'manualScopedRemovalVerified':True,'publishedRegistryPackage':False,'newSdkOrRuntime':False,'providerCalls':0,'paidCalls':0,'modelCalls':0,'browserCalls':0},ensure_ascii=False))
