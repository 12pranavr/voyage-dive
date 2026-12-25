ObjC.import('CoreGraphics'); ObjC.import('Foundation');
const T = {scroll: 22, keydown: 10, move: 5, click: 1, flags: 12};
const count = () => { const o = {}; for (const k in T) o[k] = [$.CGEventSourceCounterForEventType(1, T[k]), $.CGEventSourceCounterForEventType(0, T[k])]; return o; };
const wins = () => ObjC.deepUnwrap(ObjC.castRefToObject($.CGWindowListCopyWindowInfo(1, 0))).map(w => [w.kCGWindowNumber, w.kCGWindowOwnerName, w.kCGWindowLayer, w.kCGWindowBounds.X, w.kCGWindowBounds.Y, w.kCGWindowBounds.Width, w.kCGWindowBounds.Height]);
let a = count(), w0 = wins(), moved = {}; const out = [];
for (let i = 0; i < 8; i++) {
  $.NSThread.sleepForTimeInterval(.5); const b = count(), w1 = wins(); const line = [];
  for (const k in T) { const h = b[k][0] - a[k][0], s = b[k][1] - a[k][1]; if (h || s) line.push(k + ' hardware ' + h + ' all ' + s); }
  for (const w of w1) { const o = w0.find(x => x[0] === w[0]); if (o && (o[3] !== w[3] || o[4] !== w[4] || o[5] !== w[5] || o[6] !== w[6])) moved[w[1] + ' layer ' + w[2]] = (moved[w[1] + ' layer ' + w[2]] || 0) + 1; }
  out.push((i + 1) * .5 + ' s: ' + (line.join(', ') || 'nothing')); a = b; w0 = w1;
}
out.push('windows that moved: ' + JSON.stringify(moved)); out.push('in front: ' + JSON.stringify(w0.filter(x => x[2] >= 0).slice(0, 14).map(x => x.slice(1))));
out.join('\n');
