"""Wishes in many breaths, talk between people and a greeting after the click, into the real Jarvis with the real Claude, on the made-up screens of talk.py. Nothing is done on this Mac. breaths.py runs all (about fifteen questions, which count toward the limits of the owner's plan), breaths.py long only one."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); only = sys.argv[1:]; src = open(HERE + '/talk.py').read().split("\nif '/' in group[0]")[0]
sys.argv = ['x', 'none']; g = {'__file__': HERE + '/talk.py', '__name__': 'talks'}; exec(compile(src, HERE + '/talk.py', 'exec'), g); J, T, spin, clock = g['J'], g['T'], g['spin'], g['clockwise']
def breaths(*parts, after=14):
    """("find me a", 1.4): words, and for how long it is quiet after them, whatever Jarvis does meanwhile."""
    for text, quiet in parts:
        a, w = clock[0], text.split(); J.event({'ev': 'voice', 'on': True, 't': T()})
        for n in range(1, len(w) + 1): clock[0] += .19; J.event({'ev': 'words', 'text': ' '.join(w[:n]), 'final': False, 'from': a, 'to': clock[0], 't': T()}); spin(.19)
        last = T(); J.event({'ev': 'voice', 'on': False, 't': T()}); spin(.3); J.event({'ev': 'words', 'text': text, 'final': True, 'from': a, 'to': clock[0], 't': T()}); clock[0] += quiet; spin(max(0, quiet - .3))
    spin(3); spin(after, lambda: not J.hand.busy() and not J.full); spin(1.5); g['over'] = T(); return last
def long():
    x = breaths(('see the thing is', 1.5), ('I want to make a cake for my sister', 2.2), ('and she does not like chocolate at all', 2.4), ('so maybe something with mango in it', 2.6), ('it should be ready in one hour', 2.3), ('with a picture of how it looks', 0)); g['goes']('a long wish in six breaths', x, ['mango'], never='chocolate cake')
def aside(): x = breaths(('can you find me a recipe for a mango cake', 2.1), ('yeah tell her I am coming down in five minutes', 0), after=20); g['goes']('a wish, and then words for somebody else', x, ['mango'])
def click(): J.woke = T() + 30; x = breaths(('how are you', 0)); g['tell'](bool(g['card']()) and not g['did'], 'how are you, right after the click', x, 'an answer')
def phone(): J.woke = T() + 30; x = breaths(('mom I will come in five minutes', 1.8), ('yes yes I ate already', 0)); g['tell'](not g['card']() and not g['did'], 'the phone, right after the click', x, 'nothing')
def room(): J.woke = 0; x = breaths(('did you see that his cycle was standing there', 1.9), ('he told me that he will take it tomorrow', 2.2), ('and then she was laughing the whole time', 0), after=8); g['tell'](not g['card']() and not g['did'], 'people talk in the room', x, 'nothing')
def short(): x = breaths(('find a video about fixing the brakes of a cycle', 0)); g['goes']('a short wish', x, ['brake'])
for f in (long, aside, click, phone, room, short):
    if not only or f.__name__ in only: f(); g['rest']('youtube')
print('cost', round(J.mind.cost, 3), 'for', J.mind.asked, 'answers |', 'ALL GOOD' if not g['bad'] else f'{g["bad"]} BAD', flush=True); J.mind.p and J.mind.p.kill(); os._exit(0)
