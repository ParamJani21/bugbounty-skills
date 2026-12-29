#!/usr/bin/env node
// Lists message listeners and prototype pollution on pages, logged out. Authorized targets only.
// Usage: [CHROME=chromium] node sweep.mjs URL [URL ...]
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const urls = process.argv.slice(2);
if (!urls.length) { console.error('Usage: node sweep.mjs URL [URL ...]'); process.exit(2); }
const sleep = ms => new Promise(r => setTimeout(r, ms));
const profile = mkdtempSync(join(tmpdir(), 'sweep-'));
const chrome = spawn(process.env.CHROME || 'google-chrome-stable',
  ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--mute-audio', 'about:blank'],
  { stdio: ['ignore', 'ignore', 'pipe'] });

// Runs before the page's own scripts and records every message listener.
const hook = `(() => { const seen = window.__sweep = []; const add = EventTarget.prototype.addEventListener;
EventTarget.prototype.addEventListener = function (type, fn, ...rest) {
  if (type === 'message' && fn && (this === window || !this)) seen.push(String(fn.handleEvent || fn).slice(0, 800));
  return add.call(this || window, type, fn, ...rest); };
let own = null, wired = false; Object.defineProperty(window, 'onmessage', { configurable: true, get: () => own,
  set(fn) { own = fn; if (fn) { if (!wired) { wired = true; add.call(window, 'message', e => own && own.call(window, e)); } seen.push('onmessage = ' + String(fn).slice(0, 800)); } } }); })()`;
const keys = p => `__proto__[${p}a]=1&__proto__.${p}b=1&constructor[prototype][${p}c]=1&constructor.prototype.${p}d=1`;
const names = ['swq', 'swh'].flatMap(p => [...'abcd'].map(c => p + c));

let socket, failed = 0;
try {
  const address = await new Promise((ok, no) => {
    let log = '';
    chrome.on('error', no);
    chrome.stderr.on('data', d => { log += d; const m = log.match(/ws:\/\/\S+/); if (m) ok(m[0]); });
    setTimeout(() => no(new Error('browser did not start')), 15000).unref();
  });
  socket = new WebSocket(address);
  await new Promise((ok, no) => { socket.onopen = ok; socket.onerror = () => no(new Error('no connection to browser')); });
  let id = 0;
  const waiting = new Map();
  socket.onmessage = e => { const m = JSON.parse(e.data); if (m.id && waiting.has(m.id)) { waiting.get(m.id)(m.result || {}); waiting.delete(m.id); } };
  const call = (method, params = {}, sessionId) => new Promise(ok => {
    const n = ++id; waiting.set(n, ok); socket.send(JSON.stringify({ id: n, method, params, sessionId }));
    setTimeout(() => { if (waiting.delete(n)) ok({}); }, 10000).unref();
  });
  const visit = async raw => {
    const url = new URL(raw);
    url.search += (url.search ? '&' : '?') + keys('swq');
    url.hash = keys('swh');
    const { targetId } = await call('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await call('Target.attachToTarget', { targetId, flatten: true });
    await call('Page.enable', {}, sessionId);
    await call('Page.addScriptToEvaluateOnNewDocument', { source: hook }, sessionId);
    const nav = await call('Page.navigate', { url: url.href }, sessionId);
    await sleep(5500);
    const reply = await call('Runtime.evaluate', { returnByValue: true, expression:
      `({ at: location.origin + location.pathname, hit: ${JSON.stringify(names)}.filter(k => k in {}), list: window.__sweep || null })` }, sessionId);
    await call('Target.closeTarget', { targetId });
    const v = reply.result?.value;
    if (nav.errorText || !v?.list) { failed++; console.log(`\n${raw}\n  NOT TESTED: ${nav.errorText || 'page did not answer'}`); return; }
    const open = [...new Set(v.list.filter(s => !/origin/i.test(s)))];
    console.log([`\n${raw}`, `  final address: ${v.at}`, `  prototype pollution: ${v.hit.join(', ') || 'no'}`,
      `  message listeners: ${v.list.length}, without "origin": ${open.length}`,
      ...open.map(s => '    ' + s.replace(/\s+/g, ' ').slice(0, 400))].join('\n'));
  };
  const queue = [...urls];
  await Promise.all([0, 1, 2].map(async () => { while (queue.length) await visit(queue.shift()); }));
  console.log(`\nchecked ${urls.length - failed} of ${urls.length} pages`);
} catch (error) {
  console.error('ERROR', error.message); failed++;
} finally {
  socket?.close(); chrome.kill(); await sleep(800); rmSync(profile, { recursive: true, force: true, maxRetries: 5 });
}
process.exit(failed ? 1 : 0);
