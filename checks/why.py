"""How a sentence is judged when nobody says the name, and why: ./why.py "open the board" "very nice man". Nothing is done and nothing is sent."""
import os, sys
B = os.path.dirname(os.path.abspath(__file__)); src = open(B + '/ask.py').read(); src = src[:src.index("if '/' in group[0]: import parts")].replace('os.path.dirname(os.path.abspath(__file__))', repr(B))
words = sys.argv[1:]; sys.argv = ['x', 'none']; exec(src)
for w in words:
    for awake in (0, 30): J.last = -999; J.asks = 0; J.why = ''; print(('just after something: ' if awake else 'cold: ') + w, '->', goes(w, awake=awake), '|', J.why)
sys.stdout.flush(); os._exit(0)
