# Only the checks whose line holds one of these words, one after the other: one.py sim2 "a free sentence" "a question'"
import os, subprocess, sys, parts
O = os.path.dirname(os.path.abspath(__file__)); name, words = sys.argv[1], sys.argv[2:]; src = open(f'{O}/{name}.py').read(); n = 500
for k in range(1, n + 1):
    code = parts.part(src, k, n)
    if not code: break
    if any(w in code for w in words): print(subprocess.run([sys.executable, f'{O}/{name}.py', f'{k}/{n}'], capture_output=True, text=True).stdout.strip()[:900], flush=True)
