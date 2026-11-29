export function requireKey() {
  const key = process.env.XCROP_API_KEY;
  if (!key) {
    console.error('Set XCROP_API_KEY first. Get a free key at https://xcrop.io/dashboard');
    process.exit(1);
  }
  return key;
}

export function csvRow(values) {
  return values
    .map((v) => {
      const s = v === null || v === undefined ? '' : String(v);
      return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
    })
    .join(',');
}
