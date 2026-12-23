"""Terminal adapter for an unmodified umjunsik-lang-python interpreter."""
import ctypes
import io
import msvcrt
from pathlib import Path
import sys
import runtime

def digit():
    while True:
        k = msvcrt.getwch()
        if k in ('\x00', '\xe0'):
            msvcrt.getwch()
        elif k in '0123456789':
            return k
        elif k == '\x1b':
            return '0'

def run(path):
    code = Path(path).read_text(encoding='utf-8')
    terminal = sys.stdout
    interactive = terminal.isatty() and sys.stdin.isatty()
    if interactive:
        kernel = ctypes.windll.kernel32
        output = ctypes.c_void_p(msvcrt.get_osfhandle(terminal.fileno()))
        mode = ctypes.c_ulong()
        if not kernel.GetConsoleMode(output, ctypes.byref(mode)) or not kernel.SetConsoleMode(output, mode.value | 4):
            raise RuntimeError("Use Windows Terminal with VT support.")
        flush = io.StringIO()
        sys.stdout = flush
        def read():
            terminal.write(flush.getvalue())
            terminal.flush()
            flush.seek(0)
            flush.truncate()
            return digit()
        if '--line' not in sys.argv:
            runtime.input = read
        else:
            sys.stdout = terminal
        terminal.write('\033[?25l')
    try:
        runtime.Umjunsik().compile(code, errors=-1)
    finally:
        if interactive:
            sys.stdout = terminal
            terminal.write(flush.getvalue()+'\033[0m\033[?25h')
            terminal.flush()
            kernel.SetConsoleMode(output, mode.value)

if __name__ == '__main__':
    try:
        run(sys.argv[1])
    except (KeyboardInterrupt, EOFError):
        pass
