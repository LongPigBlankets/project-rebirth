/** Reference edit/commit policy for the review editor; no hydraulic simulation. */
export function validate(contract, grade, state) {
  const range = Number.isInteger(grade) && Object.hasOwn(contract.grade_ranges_m, grade) ? contract.grade_ranges_m[grade] : null;
  if (!range) return 'Unknown dam grade.';
  if (!state || !['input', 'output'].every(k => typeof state[k] === 'number' && Number.isFinite(state[k])))
    return 'Enter a finite height for both connections.';
  for (const key of ['input', 'output']) {
    const value = state[key];
    if (value < range[0] || value > range[1]) return `Both heights must be between ${range[0]} and ${range[1]} m.`;
    if (Math.abs(value / contract.step_m - Math.round(value / contract.step_m)) > 1e-9)
      return `Use ${contract.step_m} m increments.`;
  }
  if (state.output >= state.input) return 'Outlet must be lower than inlet. Equality cannot be saved.';
  return '';
}
export function commit(contract, grade, previous, draft) {
  const error = validate(contract, grade, draft);
  return {error, saved: {...(error ? previous : draft)}};
}
export function restore(contract, grade, record, fallback) {
  if (!record || record.version !== 1 || record.grade !== grade || validate(contract, grade, record.heights))
    return {error: 'Saved preview was invalid. The last valid configuration is unchanged.', saved: {...fallback}};
  return {error: '', saved: {...record.heights}};
}
export function encode(contract, grade, state) {
  const error = validate(contract, grade, state);
  if (error) throw new Error(error);
  return {version: 1, grade, heights: {...state}};
}
