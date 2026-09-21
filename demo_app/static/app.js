/* Field ids differ between the normal and "drifted" build, exactly as they
   would after a front-end rewrite. The test suite must survive both. */
const DRIFT = new URLSearchParams(location.search).get('drift') === '1';

function applyDrift() {
  if (!DRIFT) return;
  document.querySelectorAll('[data-drift-id]').forEach(el => {
    const old = el.id, next = el.getAttribute('data-drift-id');
    el.id = next;
    // a rebuild renames the id but keeps the label bound to its control
    document.querySelectorAll(`label[for="${old}"]`).forEach(l => l.setAttribute('for', next));
  });
  document.body.setAttribute('data-build', 'rebuilt');
}

const RULES = {
  fullName: v =>
    !v ? 'Full name is required'
      : !/^[A-Za-z ]+$/.test(v) ? 'Full name may contain letters and spaces only'
      : v.trim().length < 3 ? 'Full name must be at least 3 characters'
      : '',
  email: v =>
    !v ? 'Email is required'
      : !/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v) ? 'Enter a valid email address' : '',
  password: v =>
    !v ? 'Password is required'
      : v.length < 8 ? 'Password must be at least 8 characters'
      : !(/[A-Za-z]/.test(v) && /[0-9]/.test(v)) ? 'Password must contain a letter and a number'
      : '',
  confirmPassword: (v, f) =>
    !v ? 'Confirm your password' : v !== f.password ? 'Passwords do not match' : '',
  phone: v =>
    !v ? 'Phone number is required'
      : !/^[0-9]{10}$/.test(v) ? 'Phone number must be exactly 10 digits' : '',
  country: v => (!v ? 'Select a country' : ''),
  dob: v => {
    if (!v) return 'Date of birth is required';
    const d = new Date(v), now = new Date();
    if (d > now) return 'Date of birth cannot be in the future';
    const age = (now - d) / 31557600000;
    return age < 18 ? 'You must be at least 18 years old' : '';
  },
  terms: v => (v ? '' : 'You must accept the terms'),
};

function readForm() {
  const g = n => document.querySelector(`[name="${n}"]`);
  const f = {};
  for (const n of Object.keys(RULES)) {
    const el = g(n);
    if (!el) continue;
    f[n] = el.type === 'checkbox' ? el.checked : el.value;
  }
  return f;
}

function validate() {
  const f = readForm();
  let ok = true;
  for (const [name, rule] of Object.entries(RULES)) {
    if (!(name in f)) continue;
    const msg = rule(f[name], f);
    const slot = document.querySelector(`[data-error-for="${name}"]`);
    if (slot) { slot.textContent = msg; slot.hidden = !msg; }
    if (msg) ok = false;
  }
  return ok;
}
