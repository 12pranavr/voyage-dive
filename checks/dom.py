"""Reads a page with a Google Chrome that has no window. board.py, texts.py, card.py, moving.py and drawing.py use it.

Now and then such a Chrome hangs right after its start: it does nothing and never ends. So it gets only a short time, and then it is started anew."""
import shutil, subprocess
RUN = subprocess.run     # kept here, because a check may put something else in its place later


def read(call, waits=(45, 60, 170)):
    """What Chrome prints for this call, or nothing when it hung every time."""
    home = next(a.split('=', 1)[1] for a in call if a.startswith('--user-data-dir='))
    for wait in waits:
        try: return RUN(call, capture_output=True, text=True, timeout=wait).stdout
        except subprocess.TimeoutExpired: shutil.rmtree(home, ignore_errors=True)
    return ''
