import pathlib, subprocess, os, json, re, pty, select, time, termios, fcntl, signal

P = pathlib.Path(os.environ['RUNNER_TEMP']) / 'carapace-shell-qa'
P.mkdir(exist_ok=True)
os.environ.update(GH_CONFIG_DIR=str(P/'gh-config'), XDG_CONFIG_HOME=str(P/'config'), XDG_DATA_HOME=str(P/'data'), CARAPACE_BRIDGES='', GH_PROMPT_DISABLED='1', NODE_OPTIONS='--require=/nonexistent/must-not-start-node.cjs', SOCIALMEDIASCRAPER_GH_CACHE=str(P/'cache'))
checks = []
def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)

check('real network namespace without external interface', all(line.strip().split(':')[0] == 'lo' for line in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]))
launchers = [f for f in P.rglob('gh-socialmediascraper') if f.is_file() and (f.parent/'lib/cache.cjs').is_file()]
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

    # Actual Readline completion in a task-owned pseudo-terminal. Never press
    # Enter on a product command. Bash clears COMPREPLY after completing;
    # observe the actual displayed suggestions instead, then Ctrl-C.
    master, slave = pty.openpty()
    def own_terminal():
        os.setsid()
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    terminal_env = os.environ.copy()
    terminal_env.update(PS1='SMS_QA_PROMPT> ', TERM='xterm-256color', LC_ALL='C.UTF-8')
    shell = subprocess.Popen(['bash', '--noprofile', '--norc', '-i'], stdin=slave, stdout=slave, stderr=slave, env=terminal_env, preexec_fn=own_terminal)
    os.close(slave)
    transcript = bytearray()
    pending = bytearray()
    def read_until(marker, timeout=30):
        end = time.monotonic() + timeout
        while marker not in pending:
            if time.monotonic() > end:
                raise AssertionError('Readline timeout ' + repr(bytes(pending)[-1200:]))
            ready, _, _ = select.select([master], [], [], min(1, end-time.monotonic()))
            if ready:
                data = os.read(master, 65536)
                if not data:
                    raise AssertionError('Unexpected PTY EOF')
                pending.extend(data)
                transcript.extend(data)
        position = pending.index(marker) + len(marker)
        output = bytes(pending[:position])
        del pending[:position]
        return output
    def send(text):
        os.write(master, text)
    try:
        read_until(b'SMS_QA_PROMPT> ')
        send(b"source <(carapace gh bash); bind 'set show-all-if-ambiguous on'; bind 'set completion-query-items 0'; printf 'SMS_SETUP_OK\\n'\n")
        read_until(b'SMS_SETUP_OK\r\n')
        read_until(b'SMS_QA_PROMPT> ')
        cases = [
            ('gh socialmediascraper inspect --operation tiktok_pro', 'prefix'),
            ('gh socialmediascraper preview --', 'flags'),
            ('gh socialmediascraper preview --parameters-file ' + str(P) + '/', 'files'),
        ]
        for line, kind in cases:
            send(line.encode() + b'\t')
            if kind == 'prefix':
                displayed = read_until(b'tiktok_profile_videos')
                expected_prefix = [value for value in operations if value.startswith('tiktok_pro')]
                check('actual Readline Tab displays all fixed operation-prefix suggestions', all(value.encode() in displayed for value in expected_prefix))
            elif kind == 'flags':
                displayed = read_until(b'--parameters-file')
                check('actual Readline Tab displays both real preview flags', all(value in displayed for value in [b'--operation', b'--parameters-file']))
            else:
                displayed = read_until(b'spaces.json')
                check('actual Readline Tab displays Unicode-space caller path', '参数'.encode() in displayed and b'with' in displayed)
            print('CARAPACE_READLINE_CASE ' + json.dumps({'kind': kind, 'actualTerminalDisplay': displayed.decode(errors='replace'), 'productCommandExecuted': False}, ensure_ascii=False))
            send(b'\x03')
            read_until(b'SMS_QA_PROMPT> ')
            send(b"printf 'SMS_ABORT_OK\\n'\n")
            read_until(b'SMS_ABORT_OK\r\n')
            read_until(b'SMS_QA_PROMPT> ')
        check('actual Readline has no out-of-context compopt warning', b'not currently executing completion' not in transcript)
    finally:
        send(b'\x03')
        try:
            read_until(b'SMS_QA_PROMPT> ', timeout=3)
        except (AssertionError, OSError):
            pass
        send(b'exit\n')
        try:
            shell.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(shell.pid, signal.SIGTERM)
            shell.wait(timeout=5)
        os.close(master)
        (P/'readline-transcript.txt').write_bytes(transcript)
        print('CARAPACE_READLINE_TRANSCRIPT '+json.dumps(transcript.decode(errors='replace')))
    check('completion does not execute extension launcher', not sentinel.exists())
    check('caller file unchanged', fixture.read_text() == '{"handle":"synthetic_shell"}')
    check('no client bundle cache created', not (P/'cache').exists())
finally:
    launcher.write_bytes(original)
print('CARAPACE_BASH_QA ' + json.dumps({'checks': checks, 'scope': 'Native generated registration/callbacks and actual Bash Readline Tab in isolated PTY, Ctrl-C before product execution; not other shell or operating-system support', 'paidCalls': 0, 'providerCalls': 0, 'modelCalls': 0, 'browserCalls': 0}, ensure_ascii=False))
