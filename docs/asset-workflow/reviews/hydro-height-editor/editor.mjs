import {validate, commit, restore, encode} from './height-state.mjs';
const $ = selector => document.querySelector(selector);
const key = 'rebirth-hydro-height-preview-v1';
let contract, grade = 2, saved, draft, notice = '', storageAvailable = true;
const fmt = n => Number.isFinite(n) ? n.toFixed(1) : '—';
const different = () => ['input', 'output'].some(k => draft[k] !== saved[k]);
function fields() {
  const [minimum, maximum] = contract.grade_ranges_m[grade];
  $('#grade').value = String(grade);
  for (const kind of ['input', 'output']) {
    for (const suffix of ['height', 'range']) {
      const control = $(`#${kind}-${suffix}`);
      control.min = minimum; control.max = maximum; control.step = contract.step_m;
      control.value = Number.isFinite(draft[kind]) ? draft[kind] : '';
    }
  }
  document.querySelectorAll('.maximum').forEach(node => node.textContent = `${maximum} m`);
}
function render() {
  const error = validate(contract, grade, draft);
  const dirty = different();
  $('#save').disabled = Boolean(error) || !dirty;
  $('#cancel').disabled = !dirty;
  $('#feedback').classList.toggle('invalid', Boolean(error));
  $('#feedback').textContent = error || notice || (dirty ? 'Valid preview. Save to apply both heights together.' : 'Saved configuration. Edit either height to preview a change.');
  $('#saved-input').textContent = `Inlet ${fmt(saved.input)} m`;
  $('#saved-output').textContent = `Outlet ${fmt(saved.output)} m`;
  $('#save-state').textContent = storageAvailable ? 'Saved in this review only; the game is unchanged.' : 'Browser storage unavailable. Changes last only for this visit.';
  for (const button of document.querySelectorAll('[data-field]')) {
    const value = draft[button.dataset.field] + Number(button.dataset.delta);
    const range = contract.grade_ranges_m[grade];
    button.disabled = !Number.isFinite(value) || value < range[0] || value > range[1];
  }
  draw(error, dirty);
}
function draw(error, dirty) {
  const max = contract.grade_ranges_m[grade][1], base = 466, scale = 342 / (max + .5);
  const y = h => base - h * scale;
  const good = {input: '#7adecf', output: '#f2be75'};
  const colour = k => error ? '#ff9a91' : good[k];
  const input = Number.isFinite(draft.input) ? Math.max(0, Math.min(max + .5, draft.input)) : saved.input;
  const output = Number.isFinite(draft.output) ? Math.max(0, Math.min(max + .5, draft.output)) : saved.output;
  const iy = y(input), oy = y(output), ty = y(1.05);
  // Rounded elbows adapt without changing pipe bore; the turbine stays at 1.05 m.
  const inletPath = level => {
    const py = y(level), sign = Math.sign(ty - py) || 1, r = Math.min(14, Math.abs(ty - py) / 2);
    return `M195 ${py}H${310-r}Q310 ${py} 310 ${py+sign*r}V${ty-sign*r}Q310 ${ty} ${310+r} ${ty}H423`;
  };
  const outletPath = level => {
    const py = y(level), sign = Math.sign(py - ty) || 1, r = Math.min(14, Math.abs(ty - py) / 2);
    return `M558 ${ty}H${650-r}Q650 ${ty} 650 ${ty+sign*r}V${py-sign*r}Q650 ${py} ${650+r} ${py}H766`;
  };
  let grid = '';
  for (let h = 0; h <= max; h += .5) {
    grid += `<path d="M100 ${y(h)}H810" stroke="#58717a" stroke-opacity="${Number.isInteger(h) ? .35 : .13}" ${Number.isInteger(h) ? '' : 'stroke-dasharray="2 8"'}/>`;
    if (Number.isInteger(h) || max <= 2) grid += `<text x="79" y="${y(h)+5}" fill="#b9ced1" font-size="13" text-anchor="end">${h.toFixed(1)} m</text>`;
  }
  const wallColour = ['','#735b42','#79554e','#667b80'][grade];
  const wall = `<path d="M382 ${y(max)}H527L578 ${base}H341Z" fill="${wallColour}" opacity=".38" stroke="#879fa3" stroke-dasharray="6 6"/><path d="M382 ${y(max)}H527L578 ${base}H341Z" fill="url(#concrete)"/><text x="455" y="${y(max)+23}" fill="#bdced0" font-size="11" text-anchor="middle">G${grade} HEIGHT ENVELOPE</text>`;
  const pipe = (d, c) => `<path d="${d}" stroke="#112028" stroke-width="25" stroke-linejoin="round" fill="none"/><path d="${d}" stroke="url(#metal)" stroke-width="18" stroke-linejoin="round" fill="none"/><path d="${d}" stroke="${c}" stroke-width="3" stroke-linejoin="round" fill="none"/>`;
  const mouth = (x, py, c) => `<rect x="${x-7}" y="${py-20}" width="14" height="40" rx="3" fill="#183238" stroke="${c}" stroke-width="3"/><path d="M${x-15} ${py-10}H${x+15}M${x-15} ${py+10}H${x+15}" stroke="${c}" stroke-width="2"/>`;
  const ghost = (k, x) => `<path d="M${x-40} ${y(saved[k])}H${x+80}" stroke="#e1edef" stroke-width="2" stroke-dasharray="5 5" opacity=".55"/><circle cx="${x}" cy="${y(saved[k])}" r="18" fill="none" stroke="#e1edef" stroke-dasharray="4 5" opacity=".55"/>`;
  const supports = [310,650].map(x => `<path d="M${x+22} ${y(max)+12}V${base}M${x+9} ${base}H${x+35}" stroke="#415a64" stroke-width="9"/>`).join('');
  const clamps = [[310,(iy+ty)/2-27],[650,(oy+ty)/2-27]].map(([x,py]) => `<path d="M${x-13} ${py+27}H${x+26}" stroke="#91a5aa" stroke-width="7"/>`).join('');
  $('#drawing').innerHTML = `${grid}${wall}${supports}<path d="M99 ${base+3}H811" stroke="#96a5a0" stroke-width="4"/>${dirty?ghost('input',208)+ghost('output',752):''}${pipe(inletPath(input),colour('input'))}${pipe(outletPath(output),colour('output'))}${clamps}${mouth(208,iy,colour('input'))}${mouth(752,oy,colour('output'))}<rect x="423" y="${ty-31}" width="135" height="62" rx="17" fill="#732f32" stroke="#bd6162" stroke-width="2"/><circle cx="489" cy="${ty}" r="23" fill="#223b43" stroke="#c4d1d2" stroke-width="3"/><path d="M489 ${ty-19}V${ty+19}M470 ${ty}H508" stroke="#c4d1d2" stroke-width="5"/><path d="M435 ${ty+32}V${base}M546 ${ty+32}V${base}" stroke="#768688" stroke-width="11"/><text x="489" y="${base+30}" fill="#d7e4e3" text-anchor="middle" font-size="13">Fixed turbine · 1.05 m connection</text><text x="193" y="${iy-31}" fill="${colour('input')}" text-anchor="middle" font-size="17" font-weight="600">IN ${fmt(draft.input)} m</text><text x="752" y="${oy-31}" fill="${colour('output')}" text-anchor="middle" font-size="17" font-weight="600">OUT ${fmt(draft.output)} m</text><path d="M135 ${iy}H177" stroke="${colour('input')}" stroke-width="3" marker-end="url(#arrow-in)"/><path d="M789 ${oy}H835" stroke="${colour('output')}" stroke-width="3" marker-end="url(#arrow-out)"/><text x="100" y="533" fill="#adbec4" font-size="12">Shared bed datum: 0 m · labelled openings move; turbine and foundation stay fixed</text>`;
  $('#visual-caption').textContent = error ? 'Invalid draft — saved configuration is unchanged.' : `Connection drop ${fmt(draft.input - draft.output)} m · ${dirty ? 'unsaved preview' : 'saved'} · not a power estimate`;
}
function persist() {
  try { localStorage.setItem(key, JSON.stringify(encode(contract, grade, saved))); storageAvailable = true; }
  catch { storageAvailable = false; }
}
async function start() {
  const response = await fetch('./contract.json');
  if (!response.ok) throw new Error('Could not load the height contract.');
  contract = await response.json();
  saved = {...contract.defaults_m};
  try {
    const raw = localStorage.getItem(key);
    if (raw) {
      const record = JSON.parse(raw);
      const candidateGrade = record && record.grade;
      const restored = restore(contract, candidateGrade, record, saved);
      if (!restored.error) { grade = candidateGrade; saved = restored.saved; }
      else notice = restored.error;
    }
  } catch { notice = 'Could not load the saved preview. Using the valid starting configuration.'; }
  draft = {...saved};
  document.querySelectorAll('button, input, select').forEach(node => node.disabled = false);
  fields(); render();
  for (const kind of ['input', 'output']) for (const suffix of ['height', 'range']) {
    $(`#${kind}-${suffix}`).addEventListener('input', event => {
      draft[kind] = event.target.valueAsNumber; notice = '';
      const other = $(`#${kind}-${suffix === 'height' ? 'range' : 'height'}`);
      other.value = Number.isFinite(draft[kind]) ? draft[kind] : '';
      render();
    });
  }
  document.querySelectorAll('[data-field]').forEach(button => button.addEventListener('click', () => {
    draft[button.dataset.field] += Number(button.dataset.delta); notice = ''; fields(); render();
  }));
  $('#save').addEventListener('click', () => {
    const result = commit(contract, grade, saved, draft);
    if (result.error) { notice = result.error; render(); return; }
    saved = result.saved; persist(); notice = 'Heights saved. You can adjust them again at any time.'; fields(); render();
  });
  $('#cancel').addEventListener('click', () => { draft = {...saved}; notice = 'Edits cancelled. Saved heights restored.'; fields(); render(); });
  $('#grade').addEventListener('change', event => {
    const next = Number(event.target.value);
    if (different()) { notice = 'Save or cancel your height edits before changing the preview grade.'; fields(); render(); return; }
    const error = validate(contract, next, saved);
    if (error) { notice = `These saved heights do not fit G${next}. Lower them and save before switching.`; fields(); render(); return; }
    grade = next; draft = {...saved}; persist(); notice = 'Grade changed; both saved heights were preserved.'; fields(); render();
  });
}
start().catch(error => { $('#feedback').classList.add('invalid'); $('#feedback').textContent = error.message; });
