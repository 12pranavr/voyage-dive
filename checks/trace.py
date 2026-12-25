# jarvis.py on a recording: finished sentences and what was done. Nothing is done on the screen, only the signs show.
import os, sys, importlib.util, importlib.machinery
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = __import__('tempfile').mkdtemp() + '/'; sys.dont_write_bytecode = True
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.getcwd())
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); f = sys.argv[1]; sys.argv = ['jarvis.py']; spec.loader.exec_module(j)
t0 = j.clock(); old = j.Jarvis.event; pill = j.pill; every = '-v' in os.environ.get('SHOW', '')
def event(self, e):
    if e.get('ev') != 'loud' and (every or e['ev'] != 'words' or e['final']): print(f'{j.clock() - t0:6.2f}', {k: round(v, 2) if isinstance(v, float) else v for k, v in e.items() if k != 't'}, flush=True)
    old(self, e)
def sign(*a, **k):
    if j.shown != (a + ('', '', ''))[:3] + (k.get('dot', False),): print(f'{j.clock() - t0:6.2f} SIGN', a, k or '', flush=True)
    pill(*a, **k)
j.Jarvis.event = event; j.pill = sign; j.log = lambda *a: print(f'{j.clock() - t0:6.2f} >>>>', a[:2], [round(x) for x in a[2:]], flush=True); J = j.Jarvis(); J.live(f); pill('gone'); os._exit(0)
