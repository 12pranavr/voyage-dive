// The page of the overlay by itself: osascript -l JavaScript checks/page.js. It lies in a web view without a window, so nothing is on the screen and no key is taken from anybody.
ObjC.import('Cocoa'); ObjC.import('WebKit');
function run(argv) {
  const here = $.NSFileManager.defaultManager.currentDirectoryPath.js, file = argv[0] || here + (/checks$/.test(here) ? '/..' : '') + '/stage/overlay.html', url = $.NSURL.fileURLWithPath(file).URLByStandardizingPath, web = $.WKWebView.alloc.initWithFrame($.NSMakeRect(0, 0, 1512, 982)), rows = [];
  const turn = s => $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(s)), until = (f, s) => { const end = Date.now() + s * 1000; while (!f() && Date.now() < end) turn(.01); return f() };
  web.loadFileURLAllowingReadAccessToURL(url, url.URLByDeletingLastPathComponent); until(() => !web.loading, 8);
  /** Runs code in the page and waits for what it returns. */
  function js(code, s = 5) {
    let out, done = false; const ask = (text, then) => web.evaluateJavaScriptCompletionHandler(text, (r, e) => then(r && !r.isNil() ? ObjC.unwrap(r) : null, e && !e.isNil()));
    ask(`window.out=undefined;(async()=>{${code}})().then(r=>window.out=JSON.stringify(r??null),e=>window.out=JSON.stringify('ERROR '+e.message));1`, (r, wrong) => { if (wrong) { out = '"ERROR not run"'; done = true } });
    const end = Date.now() + s * 1000; let waits = false;
    while (!done && Date.now() < end) { if (!waits) { waits = true; ask('window.out', r => { waits = false; if (typeof r === 'string') { out = r; done = true } }) } turn(.004) }
    return done ? JSON.parse(out) : 'ERROR no answer';
  }
  const check = (name, got, want) => { const a = JSON.stringify(got), b = JSON.stringify(want); rows.push(a === b ? 'ok  ' + name : `BAD ${name} WRONG: got ${a} and not ${b}`) };
  // what the page told the app since the last time, without the places that can be clicked
  js(`window.told=()=>{const t=(window.sent||[]).filter(m=>!m.hot);window.sent=[];return t};window.press=(key,more)=>box.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true,cancelable:true,...more}));window.write=t=>{box.value=t;box.dispatchEvent(new Event('input'))};told()`);

  // ---- typing in place of speaking
  check('it listens, and there is a keyboard to press', js(`await stage.take([{a:'jarvis',state:'awake',text:'I am listening'}]);const z=stage.hots().find(z=>z.k==='type');told();stage.click(z.r[0]+9,z.r[1]+9);return told()`), [{ ev: 'jarvis', what: 'type' }]);
  check('no keyboard beside the small sign, nor while it works', js(`const has=async q=>{await stage.take([{a:'jarvis',...q}]);return stage.hots().some(z=>z.k==='type')};return [await has({state:'awake',dot:true}),await has({state:'do',text:'x'}),await has({state:'off',text:'x'})]`), [false, false, false]);
  check('the field opens and takes the keyboard', js(`await stage.take([{a:'jarvis',state:'awake',text:'I am listening',dot:true}]);told();const open=await stage.take([{a:'type',on:true}]);return [open,told(),document.activeElement===box,jarvis.classList.contains('dot')]`), [true, [{ typing: true }], true, false]);
  check('it stands under the sign, also under a long one', js(`const low=()=>rect(ask)[1]-rect(jarvis)[1]-rect(jarvis)[3],a=low()>2&&low()<16;await stage.take([{a:'jarvis',state:'do',text:'word '.repeat(60)}]);return [a,low()>2&&low()<16,stage.hots().some(z=>z.k==='type')]`), [true, true, true]);
  check('Return gives the keyboard back first, then the words go out', js(`write('  open notes ');press('Enter');return [told(),ask.classList.contains('on'),box.value]`), [[{ typing: false }, { ev: 'jarvis', what: 'typed', text: 'open notes' }], false, '']);
  check('nothing written, nothing sent', js(`await stage.take([{a:'type',on:true}]);told();write('  ');press('Enter');return [told(),ask.classList.contains('on')]`), [[], true]);
  check('half a letter of another alphabet is no Return', js(`write('नम');press('Enter',{isComposing:true});return [told(),box.value]`), [[], 'नम']);
  check('Escape closes it and says so, and the words are still there', js(`press('Escape');const a=told();await stage.take([{a:'type',on:true}]);return [a,box.value,box.selectionStart,box.selectionEnd]`), [[{ typing: false }, { ev: 'jarvis', what: 'typing', on: false, esc: true }], 'नम', 0, 2]);
  check('the arrow brings back the last lines, and down again what stood there', js(`write('scroll down');press('Enter');await stage.take([{a:'type',on:true}]);write('new');const a=[];for(const k of ['ArrowUp','ArrowUp','ArrowUp','ArrowDown','ArrowDown'])press(k),a.push(box.value);told();return a`), ['scroll down', 'open notes', 'open notes', 'scroll down', 'new']);
  check('while somebody types it stays open for Jarvis, and closes when the keys rest', js(`write('hel');const a=await stage.take([{a:'type',idle:.3}]);await wait(400);told();const b=await stage.take([{a:'type',idle:.3}]);return [a,b,told()]`), [true, false, [{ typing: false }, { ev: 'jarvis', what: 'typing', on: false, esc: false }]]);
  check('clearing the screen and closing Jarvis take the field away', js(`const a=[];for(const q of [{a:'clear'},{a:'jarvis',state:'off',text:'x'},{a:'jarvis',state:'gone'}]){await stage.take([{a:'type',on:true}]);await stage.take([q]);a.push(ask.classList.contains('on'))}return a`), [false, false, false]);
  check('marks alone leave it open', js(`await stage.take([{a:'type',on:true},{a:'clear',what:'marks'},{a:'clear',what:'tags'},{a:'hush'}]);const a=ask.classList.contains('on');await stage.take([{a:'type'}]);told();return a`), true);

  const bad = rows.filter(r => r.startsWith('BAD')).length; return rows.join('\n') + '\n' + (bad ? bad + ' BAD' : 'ALL GOOD');
}
