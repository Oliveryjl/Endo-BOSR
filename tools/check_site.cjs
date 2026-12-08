'use strict';
// Source/model checks only; browser layout is reviewed separately.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const base = path.resolve(__dirname, '..');
const api = require('../docs/preview.js');
assert.equal(api.cols * api.rows, 240);
assert.equal(api.occupied.size, 25);
assert.equal(api.support.size, 55);
assert.equal([...api.extra].filter(x => api.occupied.has(x)).length, 0);
for (const layer of ['occupancy', 'support', 'preserved']) {
  assert.equal(api.descriptions[layer].length, 3);
  for (let i = 0; i < 240; i++) assert.match(api.cellColor(i, layer), /^#[0-9a-f]{6}$/);
}
assert.equal(api.descriptions.preserved[1] + api.support.size, 240);
for (const key of ['audit', 'model', 'paper']) for (const field of ['kicker','title','copy','tree','note']) assert.ok(api.components[key][field]);
assert.match(api.components.model.copy, /withheld/);
assert.equal(api.components.audit.locked, false);
for (const key of ['model', 'paper']) {
  assert.equal(api.components[key].locked, true);
  assert.ok(api.components[key].lockTitle);
  assert.ok(api.components[key].lockDescription);
}
const html = fs.readFileSync(path.join(base, 'docs/index.html'), 'utf8');
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(x => x[1]);
assert.equal(new Set(ids).size, ids.length, 'Duplicate HTML id');
assert.match(html, /id="locked-source" hidden/);
assert.match(html, /class="placeholder-lines" aria-hidden="true"/);
assert.ok(ids.includes('locked-title') && ids.includes('locked-description'));
for (const match of html.matchAll(/(?:src|href)="([^"]+)"/g)) {
  const url = match[1];
  if (url === '#') continue;
  if (url.startsWith('#')) assert.ok(ids.includes(url.slice(1)), 'Missing anchor ' + url);
  else {
    assert.ok(!/^(?:https?:|data:|javascript:)/.test(url), 'Unexpected external/inline resource');
    assert.ok(fs.existsSync(path.resolve(base, 'docs', url)), 'Missing local asset ' + url);
  }
}
for (const match of html.matchAll(/<img\b[^>]+>/g)) {
  assert.match(match[0], /\balt="[^"]+"/);
  assert.match(match[0], /\bwidth="\d+"/);
  assert.match(match[0], /\bheight="\d+"/);
}
console.log('Site checks passed: 3 layers, 3 release panels, 720 cell states, local references and image semantics.');
