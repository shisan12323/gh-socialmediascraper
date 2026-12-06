import pathlib, subprocess, os, json, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
T = ROOT/'.test'
P = pathlib.Path(os.environ['RUNNER_TEMP']) / 'carapace-shell-qa'
P.mkdir(exist_ok=True)
os.environ.update(GH_CONFIG_DIR=str(T/'gh-config'), XDG_CONFIG_HOME=str(T/'config'), XDG_DATA_HOME=str(T/'data'), CARAPACE_BRIDGES='', GH_PROMPT_DISABLED='1', NODE_OPTIONS='--require=/nonexistent/must-not-start-node.cjs', SOCIALMEDIASCRAPER_GH_CACHE=str(P/'cache'))
checks = []
def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)

check('real network namespace without external interface', all(line.strip().split(':')[0] == 'lo' for line in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
launchers = [f for f in T.rglob('gh-socialmediascraper') if f.is_file() and (f.parent/'lib/cache.cjs').is_file()]
check('exactly one actual installed extension exists in owned data', len(launchers) == 1)
launcher = launchers[0]
sentinel = P/'extension-executed'
original = launcher.read_bytes()
launcher.write_text('#!/bin/sh\necho executed >> "' + str(sentinel) + '"\nexit 95\n')
fixture = P/'参数 with spaces.json'
fixture.write_text('{"handle":"synthetic_shell"}')
source = pathlib.Path(os.environ['RUNNER_TEMP'])/'carapace-source/completers/linux/gh-socialmediascraper_completer/cmd/action/operations.go'
operations = re.findall(r'"([a-z0-9_]+)"', source.read_text())
check('fixed catalog has exactly 197 identifiers', len(set(operations)) == 197 and len(operations) == 197)
script = P/'callback.bash'
script.write_text(r'''#!/bin/bash
set -u
source <(carapace gh bash)
registration=$(complete -p gh)
[[ "$registration" == *" -F "* ]] || exit 72
function_name=${registration#* -F }
function_name=${function_name%% *}
COMP_LINE=$TEST_COMP_LINE
COMP_POINT=${#COMP_LINE}
COMP_TYPE=9
COMP_WORDS=(gh socialmediascraper)
"$function_name" gh "" "" || :
printf '%s\0' "${COMPREPLY[@]}"
''')

def complete(line):
    environment = os.environ.copy()
    environment['TEST_COMP_LINE'] = line
    result = subprocess.run(['bash', '--noprofile', '--norc', str(script)], env=environment, capture_output=True, timeout=60)
    if result.returncode:
        raise AssertionError(result.stderr.decode())
    values = [value for value in result.stdout.decode().split('\0') if value]
    print('CARAPACE_BASH_CALLBACK ' + json.dumps({'line': line, 'values': values, 'stderr': result.stderr.decode()}, ensure_ascii=False))
    return values

try:
    values = complete('gh socialmediascraper inspect --operation ')
    check('registered Bash callback returns exact 197 IDs through native gh extension bridge', set(values) == set(operations) and len(values) == 197)
    values = complete('gh socialmediascraper inspect --operation tiktok_pro')
    check('Bash operation prefix matches fixed catalog', set(values) == {value for value in operations if value.startswith('tiktok_pro')})
    values = complete('gh socialmediascraper search --limit ')
    check('Bash actual limits 1 to 20', set(values) == set(map(str, range(1, 21))))
    values = complete('gh socialmediascraper preview --')
    check('Bash exposes only real preview flags', set(values) == {'--operation', '--parameters-file'})
    values = complete('gh socialmediascraper preview --parameters-file ' + str(P) + '/')
    check('Bash escaped Unicode-space caller path is offered', any('参数' in value and 'with' in value and 'spaces.json' in value for value in values))

    from readline_driver import capture_tab
    setup = "source <(carapace gh bash); bind 'set show-all-if-ambiguous on'; bind 'set completion-query-items 0'"
    cases = [('gh socialmediascraper inspect --operation tiktok_pro', 'prefix', b'tiktok_profile_videos'), ('gh socialmediascraper preview --', 'flags', b'--parameters-file'), ('gh socialmediascraper preview --parameters-file '+str(P)+'/', 'files', b'spaces.json')]
    for line,kind,marker in cases:
        result = capture_tab(setup,line,marker,os.environ.copy())
        displayed = result['display']
        if kind=='prefix':
            check('actual Readline Tab displays all fixed operation-prefix suggestions',all(value in displayed for value in operations if value.startswith('tiktok_pro')))
        elif kind=='flags':
            check('actual Readline Tab displays both real preview flags',all(value in displayed for value in ['--operation','--parameters-file']))
        else:
            check('actual Readline Tab displays Unicode-space caller path','参数' in displayed and 'with' in displayed)
        check('actual Readline has no out-of-context compopt warning '+kind,'not currently executing completion' not in result['transcript'])
        print('CARAPACE_READLINE_CASE '+json.dumps({'kind':kind,**result,'ownedPtyTerminatedBeforeEnter':True},ensure_ascii=False))
    check('completion does not execute extension launcher', not sentinel.exists())
    check('caller file unchanged', fixture.read_text() == '{"handle":"synthetic_shell"}')
    check('no client bundle cache created', not (P/'cache').exists())
finally:
    launcher.write_bytes(original)
print('CARAPACE_BASH_QA ' + json.dumps({'checks': checks, 'scope': 'Native generated registration/callbacks and actual Bash Readline Tab in isolated PTY, owned PTY terminated before Enter; not other shell or operating-system support', 'paidCalls': 0, 'providerCalls': 0, 'modelCalls': 0, 'browserCalls': 0}, ensure_ascii=False))
