"""Capture real Tab output in a disposable Bash PTY, never Enter a product line."""
import os, subprocess, pty, termios, fcntl, select, time, signal, struct

def capture_tab(setup, line, marker, environment, timeout=30):
    assert '\n' not in line and '\r' not in line
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 120, 0, 0))
    def own_terminal():
        os.setsid()
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    env = environment.copy()
    env.update(PS1='SMS_QA_PROMPT> ', TERM='xterm-256color', LC_ALL='C.UTF-8')
    shell = subprocess.Popen(['/bin/bash','--noprofile','--norc','-i'], stdin=slave, stdout=slave, stderr=slave, env=env, preexec_fn=own_terminal)
    os.close(slave)
    transcript = bytearray()
    pending = bytearray()
    def read_until(wanted):
        end = time.monotonic()+timeout
        while wanted not in pending:
            if time.monotonic()>end:
                raise AssertionError('PTY observation timeout: '+repr(bytes(transcript)[-2500:]))
            if select.select([master],[],[],min(1,end-time.monotonic()))[0]:
                data=os.read(master,65536)
                if not data:
                    raise AssertionError('Unexpected owned PTY EOF')
                pending.extend(data)
                transcript.extend(data)
        end=pending.index(wanted)+len(wanted)
        result=bytes(pending[:end])
        del pending[:end]
        return result
    try:
        read_until(b'SMS_QA_PROMPT> ')
        os.write(master,(setup+"; printf 'SMS_SETUP_OK\\n'\n").encode())
        read_until(b'SMS_SETUP_OK\r\n')
        read_until(b'SMS_QA_PROMPT> ')
        # The only input to this product line is a Tab, never an Enter.
        os.write(master,line.encode()+b'\t')
        display=read_until(marker)
        return {'display':display.decode(errors='replace'),'transcript':transcript.decode(errors='replace'),'productLineEntered':False}
    finally:
        # Bash can redraw a prompt with cursor codes and clears COMPREPLY.
        # Avoid making either representation a synchronization prerequisite.
        # Terminate only this test-created session, with no further shell input.
        os.close(master)
        if shell.poll() is None:
            shell.kill()
        shell.wait(timeout=5)
