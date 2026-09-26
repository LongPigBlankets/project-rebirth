import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {validate, commit, restore, encode} from './height-state.mjs';
const contract = JSON.parse(readFileSync(new URL('../../../../data/catalog/hydro_connections.json', import.meta.url)));
let pairs = 0;
for (const grade of [1, 2, 3]) {
  const [minimum, maximum] = contract.grade_ranges_m[grade];
  for (let input = minimum; input <= maximum; input += .5) for (let output = minimum; output <= maximum; output += .5) {
    const state = {input, output}, previous = {...contract.defaults_m};
    assert.equal(validate(contract, grade, state) === '', output < input);
    const result = commit(contract, grade, previous, state);
    assert.deepEqual(result.saved, output < input ? state : previous);
    assert.deepEqual(previous, contract.defaults_m);
    if (output < input) assert.deepEqual(restore(contract, grade, encode(contract, grade, state), previous).saved, state);
    else assert.throws(() => encode(contract, grade, state));
    pairs++;
  }
}
for (const input of [NaN, Infinity, -Infinity, -1, 0, .5, 1.25, 10.5, '2', null, undefined])
  assert.notEqual(validate(contract, 3, {input, output: 1}), '');
for (const bad of [null, {}, {version: 2, grade: 2, heights: {input: 2, output: 1}}, {version: 1, grade: 1, heights: {input: 3, output: 1}}, {version: 1, grade: 2, heights: {input: 1, output: 1}}]) {
  const result = restore(contract, 2, bad, contract.defaults_m);
  assert.notEqual(result.error, ''); assert.deepEqual(result.saved, contract.defaults_m);
}
for (const grade of [9, 0, -1, 1.5, '2', '__proto__', 'constructor', null, undefined])
  assert.notEqual(validate(contract, grade, {input: 2, output: 1}), '');
for (const from of [1,2]) {
  const [min,max] = contract.grade_ranges_m[from];
  for (let input = min; input <= max; input += .5) for (let output = min; output < input; output += .5)
    assert.equal(validate(contract, from+1, {input,output}), '');
}
console.log(`PASS: ${pairs} supported height pairs, rejected values, atomic commits, persistence and grade compatibility.`);
