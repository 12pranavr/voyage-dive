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
  const first = js(`return window.sent.filter(m=>m.ev)`);
  js(`window.told=()=>{const t=(window.sent||[]).filter(m=>!m.hot);window.sent=[];return t};window.press=(key,more)=>box.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true,cancelable:true,...more}));window.write=t=>{box.value=t;box.dispatchEvent(new Event('input'))};told()`);

  // ---- how it looks. Colours that change slowly stand still in a page that nobody sees, so they change at once here.
  js(`const s=document.createElement('style');s.textContent='*{transition:none!important}';document.head.append(s)`);
  const looks = `const c=(e,p)=>getComputedStyle(e)[p],all=()=>[c(jarvis,'color'),c(jarvis,'backgroundColor'),c(jarvis.querySelector('.t'),'fontSize'),c(card,'color'),c(card,'backgroundColor'),c(card,'width')].join(' | ').replace(/0\\.\\d+/g,n=>(+n).toFixed(2));`;
  check('a new page says that it is there, so that it gets its look', first, [{ ev: 'ready' }]);
  check('colours and size of its owner, and back again', js(looks + `await stage.take([{a:'jarvis',state:'think',text:'x'}]);const a=all();await stage.take([{a:'style',sign:['#0B1F3A','#8EC5FF'],card:['#FFFFFF','#1E3A8A'],k:1.5}]);const b=all();await stage.take([{a:'style'}]);return [b,a===all(),document.documentElement.style.length]`), ['rgb(142, 197, 255) | color(srgb 0.04 0.12 0.23 / 0.96) | 24.75px | rgb(30, 58, 138) | rgb(255, 255, 255) | 560px', true, 0]);
  check('orange and green keep their meaning, with white letters', js(looks + `await stage.take([{a:'style',sign:['#FFFFFF','#1E3A8A'],k:1}]);const a=[];for(const state of ['do','done']){await stage.take([{a:'jarvis',state,text:'x'}]);a.push(c(jarvis,'color'),c(jarvis,'backgroundColor'))}await stage.take([{a:'style'}]);return a`), ['rgb(255, 255, 255)', 'rgba(201, 80, 44, 0.97)', 'rgb(255, 255, 255)', 'rgba(24, 110, 72, 0.97)']);
  check('only real colours and a size in reach', js(looks + `await stage.take([{a:'style',sign:['red;}','url(x)'],card:7,k:99}]);const a=[document.documentElement.style.length,document.documentElement.style.getPropertyValue('--k')];await stage.take([{a:'style'}]);return a`), [1, '2']);
  check('the card makes room for the field and the sign', js(`await stage.take([{a:'jarvis',state:'awake',text:'I am listening'},{a:'card',title:'T',text:'words',r:[200,60,760,800]}]);const top=()=>card.offsetTop,a=top()>=jarvis.offsetTop+jarvis.offsetHeight&&top()<150;await stage.take([{a:'type',on:true}]);const b=top()>=ask.offsetTop+ask.offsetHeight;await stage.take([{a:'type'},{a:'clear',what:'card'}]);told();return [a,b]`), [true, true]);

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
