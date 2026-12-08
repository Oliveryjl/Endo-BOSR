/* New BOSR presentation controller. No STA slider, AAME logic or model code. */
(function (root) {
  'use strict';
  const cols = 20, rows = 12;
  // Manually authored schematic: explicitly NOT a support-selection algorithm.
  const occupied = new Set([
    43,44,63,64,83,84,103,104,123,124,143,144,163,164,183,184,
    185,186,187,188,189,190,191,192,193
  ]);
  const extra = new Set([
    23,24,42,45,62,65,82,85,102,105,122,125,142,145,162,165,
    182,194,203,204,205,206,207,208,209,210,211,212,213,214
  ]);
  const support = new Set([...occupied, ...extra]);
  const descriptions = {
    occupancy: ['OCCUPANCY', occupied.size, 'Pixels occupied by the instrument. This is not the complete permission to edit.'],
    support: ['AUTHORIZED SUPPORT', support.size, 'Occupied pixels plus selected boundary neighbors may accept a proposal.'],
    preserved: ['PRESERVED OBSERVATION', cols * rows - support.size, 'The output keeps the observed input outside the authorized support.']
  };
  const components = {
    audit: {locked:false, kicker:'AVAILABLE IN THIS REPOSITORY', title:'Result-contract auditing',
      copy:'Check that supplied support contains occupancy, that output pixels outside support are unchanged, and that a declared temporal trace uses no future frames.',
      tree:'src/bosr_audit/\n  contracts.py    artifact & timeline checks\n  io.py           lossless raster readers\n  cli.py          offline audit commands\n  release.py      explicit unavailable APIs',
      note:'A passing audit checks the supplied artifacts only. It does not validate hidden anatomy or reproduce paper metrics.'},
    model: {locked:true, lockTitle:'CORE SOURCE NOT RELEASED', lockDescription:'BRSA, reconstruction and weights are not included in the public repository.', kicker:'LOCKED / RELEASE PENDING', title:'Core model: release pending',
      copy:'The BRSA confidence predictor, support optimizer, causal reconstruction model, training recipes and checkpoints are withheld.',
      tree:'[LOCKED] BRSA implementation\n[LOCKED] Reconstruction model\n[LOCKED] Training & fine-tuning\n[LOCKED] Pretrained checkpoints',
      note:'The reserved Python entry points raise NotReleasedError. They do not return a fake reconstruction or silently copy the input.'},
    paper: {locked:true, lockTitle:'FULL ARTIFACTS RESERVED', lockDescription:'Only the sanitized previews are included. Full documents and original figures are absent.', kicker:'LOCKED / SELECTED VISUALS ONLY', title:'Full research artifacts: reserved',
      copy:'This preview contains one paired visual example and a flattened, redacted architecture excerpt. Full documents are not bundled.',
      tree:'Manuscript & supplementary   NOT INCLUDED\nFull tables & comparisons    NOT INCLUDED\nEditable PPTX / vector PDFs  NOT INCLUDED\nPrivate videos & splits      NOT INCLUDED',
      note:'There is no hidden download, full-resolution original, or removable CSS cover containing the withheld material.'}
  };
  function cellColor(index, layer) {
    if (occupied.has(index)) return layer === 'preserved' ? '#ccd2df' : '#11192b';
    if (extra.has(index)) return layer === 'support' ? '#cf602f' : '#e1e5ef';
    return layer === 'preserved' ? '#2c49d8' : '#ffffff';
  }
  const api = {cols, rows, occupied, extra, support, descriptions, components, cellColor};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (!root.document) return;
  const document = root.document;
  const cells = document.getElementById('map-cells');
  const namespace = 'http://www.w3.org/2000/svg';
  for (let i = 0; i < cols * rows; i++) {
    const rect = document.createElementNS(namespace, 'rect');
    rect.setAttribute('x', 12 + (i % cols) * 29);
    rect.setAttribute('y', 10 + Math.floor(i / cols) * 29);
    rect.setAttribute('width', 24); rect.setAttribute('height', 24);
    rect.setAttribute('rx', 2); rect.setAttribute('stroke', '#cbd2e1');
    rect.setAttribute('stroke-width', '.8'); cells.appendChild(rect);
  }
  function setLayer(layer) {
    [...cells.children].forEach((rect, index) => rect.setAttribute('fill', cellColor(index, layer)));
    document.querySelectorAll('[data-layer]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.layer === layer)));
    document.getElementById('layer-label').textContent = descriptions[layer][0];
    document.getElementById('pixel-count').textContent = descriptions[layer][1] + ' / 240';
    document.getElementById('layer-description').textContent = descriptions[layer][2];
  }
  document.querySelectorAll('[data-layer]').forEach(button => button.addEventListener('click', () => setLayer(button.dataset.layer)));
  function setRelease(key, focus) {
    const data = components[key];
    for (const [id, value] of Object.entries({'release-kicker':data.kicker,'release-name':data.title,'release-copy':data.copy,'release-tree':data.tree,'release-note':data.note})) document.getElementById(id).textContent = value;
    document.querySelectorAll('[data-release]').forEach(button => {
      const active = button.dataset.release === key;
      button.setAttribute('aria-selected', String(active)); button.tabIndex = active ? 0 : -1;
      if (active && focus) button.focus();
    });
    document.getElementById('release-panel').setAttribute('aria-labelledby', 'tab-' + key);
    document.getElementById('locked-source').hidden = !data.locked;
    if (data.locked) {
      document.getElementById('locked-title').textContent = data.lockTitle;
      document.getElementById('locked-description').textContent = data.lockDescription;
    }
  }
  const tabs = [...document.querySelectorAll('[data-release]')];
  tabs.forEach((button, index) => {
    button.addEventListener('click', () => setRelease(button.dataset.release, false));
    button.addEventListener('keydown', event => {
      let next = index;
      if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % tabs.length;
      else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index + tabs.length - 1) % tabs.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = tabs.length - 1;
      else return;
      event.preventDefault(); setRelease(tabs[next].dataset.release, true);
    });
  });
  setLayer('support');
  setRelease('audit', false);
})(typeof globalThis !== 'undefined' ? globalThis : this);
