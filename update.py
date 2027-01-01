"""A newer Jarvis: whether there is one on GitHub, what is new in it, and how it gets onto this Mac. "Jarvis, check for updates."

It asks the place this folder was cloned from, with git and without any sign-in, so nothing of its owner goes there. It only looks. Nothing is taken without their yes, and what they said yes to is exactly what comes.
A version with something in it that has to be built anew is left to Claude Code (CLAUDE.md, "Update"), because macOS may then ask for its switches again.
Nothing in here draws or makes a sound. jarvis.py does that (renews, asks_new, takes_new, renewed)."""
import json, os, re, subprocess, sys, threading

DAY, MOST = 86400, 4     # how often it looks, and how many of the news stand on the card
BUILT = re.compile(r'Sources/(?!SecondEars/)|Support/|Resources/|Package\.(?:swift|resolved)$|requirements\.txt$')     # what a pull alone does not bring: an app has to be built, or a package fetched
SWITCHED = re.compile(r'Sources/(?:Jarvis|Words|Listening|HandsCore|VoyageHands|Calls|Start)/|Support/(?!Stage)|Resources/|Package\.')     # and with these macOS forgets a switch
_ME = r"(?:you|yourself|jarvis|your ?self|your app|this jarvis)"
_NEWS = r"(?:(?:an?|any|some|new|newer|the|latest|newest|your)\b ?)*(?:updates?|versions?)"
WISH = re.compile(rf"(?:(?:ok|okay|so|and|hey|please|jarvis|now|can you|could you|will you|go and|just)\b\W*)*(?:update {_ME}|{_ME} update|(?:check|look|search)(?: on)?(?: git ?hub)? for {_NEWS}|(?:check|see|tell me) (?:if|whether) (?:there(?:'s| is| are) {_NEWS}|you are up to date)|(?:is|are) there {_NEWS}|(?:do|did) you (?:have|get|got) {_NEWS}|are you (?:up to date|the (?:latest|newest)(?: version)?)|(?:get|install|download|take) (?:the |your )?(?:new|newer|newest|latest) (?:update|version))(?: (?:for|of|on|from|to) (?:{_ME}|git ?hub))*(?:\W+(?:please|now|jarvis|man|bro|today))*\W*", re.I)
CLAUDE = 'Open Claude Code in my folder and say: Update Jarvis.'
SAYS = {'line': 'I could not reach GitHub. Is this Mac online?',
        'alone': f'My folder was not fetched with git, so I cannot do this by myself. {CLAUDE}',
        'changed': f'There is a newer version, but something in my folder was changed on this Mac, so I leave it alone. {CLAUDE}',
        'apart': f'There is a newer version, but my folder went another way than GitHub, so I leave it alone. {CLAUDE}'}


class Newer:
    def __init__(self, folder, file): self.folder, self.file, self.found, self.lock = folder, file, None, threading.Lock()

    def git(self, *a, wait=60):
        """Never asks for a password, never uses one that this Mac knows, and never waits for long."""
        env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GIT_ASKPASS': '/usr/bin/false', 'GIT_SSH_COMMAND': 'ssh -o BatchMode=yes -o ConnectTimeout=10', 'LC_ALL': 'C'}
        for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'): env.pop(k, None)
        p = subprocess.run(['/usr/bin/git', '-C', self.folder, '-c', 'credential.helper=', '-c', 'gc.auto=0', '-c', 'maintenance.auto=false', *a], capture_output=True, text=True, errors='replace', timeout=wait, env=env, stdin=subprocess.DEVNULL)
        if p.returncode: raise OSError((p.stderr or p.stdout).strip()[-300:] or f'git {a[0]}: {p.returncode}')
        return p.stdout.strip()
    def has(self, old, new):
        """Whether everything of the old one is in the new one as well."""
        try: self.git('merge-base', '--is-ancestor', old, new); return True
        except OSError: return False

    # ---- what it remembers
    def notes(self):
        try:
            with open(self.file, encoding='utf-8') as f: q = json.load(f)
            return q if isinstance(q, dict) else {}
        except (OSError, ValueError): return {}
    def note(self, **q):
        new = {k: v for k, v in {**self.notes(), **q}.items() if v is not None}
        try:
            with os.fdopen(os.open(self.file + '.new', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as f: json.dump(new, f)
            os.replace(self.file + '.new', self.file)
        except OSError: pass

    # ---- looking
    def due(self, now):
        """Once a day. Without a line to GitHub again after an hour. What was there before a restart is looked up again."""
        q = self.notes(); return not self.lock.locked() and (not 0 <= now - q.get('looked', 0) < DAY or bool(q.get('there')) and not self.found) and not 0 <= now - q.get('tried', 0) < 3600
    def look(self, now):
        """What is there: {'is': newest | new | built | changed | apart | alone | line, 'news': [...], 'old': ..., 'new': ..., 'switches': bool}."""
        with self.lock:
            try: q = self.asked()
            except (OSError, subprocess.SubprocessError) as e: q = {'is': 'line', 'why': str(e)[-200:]}
            if q['is'] == 'line': self.note(tried=now)
            else: self.found = q; self.note(looked=now, tried=None, there=q['is'] in ('new', 'built') or None)
            return q
    def asked(self):
        if not os.path.exists(os.path.join(self.folder, '.git')): return {'is': 'alone'}
        try: self.git('remote', 'get-url', 'origin'); branch = self.git('symbolic-ref', '--short', 'HEAD')
        except OSError: return {'is': 'alone'}
        self.git('fetch', '--quiet', '--no-tags', 'origin', '+refs/heads/main:refs/remotes/origin/main')
        old, new = self.git('rev-parse', 'HEAD'), self.git('rev-parse', 'refs/remotes/origin/main')
        if self.has(new, old): return {'is': 'newest'}
        if branch != 'main' or not self.has(old, new): return {'is': 'apart'}
        if self.git('status', '--porcelain', '--untracked-files=no'): return {'is': 'changed'}
        files = self.git('diff', '--name-only', '--no-renames', old, new).split('\n'); said = self.git('log', '--no-merges', '--format=%s', f'{old}..{new}').split('\n')
        return {'is': 'built' if any(BUILT.match(f) for f in files) else 'new', 'switches': any(SWITCHED.match(f) for f in files), 'news': [s[8:].strip() for s in said if s.startswith('Jarvis: ')], 'old': old, 'new': new}

    def asks(self, now):
        """Whether the card should ask now: there is a new one, and they have not put it off."""
        return bool(self.found) and self.found['is'] in ('new', 'built') and now >= self.notes().get('later', 0)
    def card(self):
        """What the card says about it. The news are the first lines of the commits that begin with "Jarvis: "."""
        q = self.found; rows = [n[0].upper() + (n if len(n) < 110 else n[:n.rfind(' ', 0, 108)] + ' …')[1:] for n in q['news'] if n][:MOST]; more = len(q['news']) - len(rows)
        news = '\n'.join(f'- {n}' for n in rows) + (f'\n- and {more} more' if more > 0 else '') if rows else 'Repairs and small things.'
        if q['is'] == 'new': return f'{news}\n\nIt takes a few seconds. What I know about you stays as it is.'
        return f'{news}\n\nParts of it have to be built anew' + (', and macOS then asks for some of my switches again' if q['switches'] else '') + f'. {CLAUDE}'

    # ---- taking
    def take(self):
        """Only after their yes. Exactly the version that was on the card. '' when it is here, otherwise why not, and then everything is as it was."""
        with self.lock:
            q = self.found
            if not q or q['is'] != 'new': return 'There is nothing new.'
            try:
                if self.git('rev-parse', 'HEAD') != q['old']: self.found = None; return 'Something else has changed my folder just now. Ask me once more.'
                self.git('merge', '--ff-only', '--quiet', q['new'])
            except (OSError, subprocess.SubprocessError): self.found = None; return f'It did not work, and nothing was changed. {CLAUDE}'
            if not self.runs():
                try: self.git('reset', '--quiet', '--keep', q['old'])     # --keep: should somebody have changed a file in this second, it stays
                except (OSError, subprocess.SubprocessError): return f'The new one does not run. {CLAUDE}'
                self.found = None; self.note(there=None); return 'The new one does not run on this Mac, so I went back to the one before. Nothing is lost.'
            self.note(there=None, later=None, came=q['new']); self.found = None; return ''
    def runs(self):
        """Whether what lies in the folder now can be started at all. It starts no Jarvis and draws nothing."""
        try: p = subprocess.run([sys.executable, '-B', os.path.join(self.folder, 'jarvis.py'), 'try', 'open notes'], capture_output=True, text=True, timeout=60, cwd=self.folder, stdin=subprocess.DEVNULL); return not p.returncode and 'open notes' in p.stdout
        except (OSError, subprocess.SubprocessError): return False
    def came(self):
        """Once after the restart: whether this is the new one."""
        new = self.notes().get('came')
        if not new: return False
        self.note(came=None)
        try: return self.git('rev-parse', 'HEAD') == new
        except (OSError, subprocess.SubprocessError): return False


def again(folder, number=None):
    """Ends this Jarvis and starts what lies in its folder now. A process of its own does that, because macOS ends the others together with Jarvis."""
    subprocess.Popen(['/bin/zsh', os.path.join(folder, 'tools/switch.sh'), str(number or os.getpid()), 'now'], start_new_session=True, stdin=subprocess.DEVNULL, cwd=folder)
