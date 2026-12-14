# Playwright QA Framework

![tests](https://github.com/Karthik6363/playwright-qa-framework/actions/workflows/tests.yml/badge.svg)

A working UI test framework in Python, built around four ideas that matter more
than the number of tests you can write with it:

| | |
|---|---|
| **Self-healing locators** | A rebuilt front end renames every id. The suite survives it, and *reports* what went stale. |
| **Test data is configuration** | Adding a test case is editing JSON. Python holds only logic. |
| **Two-way label guard** | Catches a field that was silently **added**, not just one that vanished. |
| **A run always finishes** | A hung test is aborted, not allowed to stall the build. |

Everything runs locally against a self-contained demo app — no external site,
no account, no flakiness.

```bash
pip install -r requirements.txt
playwright install --with-deps chromium
pytest
```

```
32 passed
```

---

## Why these four things

I maintain a regression suite against a product whose front end has been
rebuilt twice. Both times the rebuild renamed element ids across a whole
module. A suite written as a pile of `#css-id` selectors fails completely on
the morning of a release, and you find out from a wall of red rather than from
a design decision. These are the patterns that made that survivable.

---

## 1. Self-healing locators

A field is described by several independent ways to find it, tried in order of
stability:

```json
"email": {
  "type": "text", "label": "Email Address",
  "locator": { "testid": "email-input", "id": "email", "label": "Email Address" }
}
```

`framework/locators.py` walks `testid → id → label → role → text → css` and
uses the first strategy that matches exactly one element. When the primary
fails and a fallback succeeds, that is recorded:

```
fullName: 'id' did not resolve, healed via 'label'
```

Three properties make this honest rather than a way to hide breakage:

- **It reports.** Healing is attached to the Allure report, so stale selectors
  get fixed deliberately instead of accumulating.
- **It still fails when it should.** A field that is genuinely gone raises
  `LookupError`, never silently passes.
- **It makes the case for `data-testid`.** Fields carrying one need no healing
  at all — which is a concrete argument to hand a front-end team.

### The rebuild drill

`demo_app` serves any page with `?drift=1`, which rewrites every element id —
a front-end rebuild, on demand. CI runs the suite against it on every push:

```bash
DRIFT=1 pytest tests/test_self_healing.py
```

```
test_suite_survives_an_id_rebuild        PASSED
test_healing_is_reported_not_silent      PASSED
test_testid_fields_never_need_healing    PASSED
test_a_genuinely_absent_field_still_fails PASSED
```

---

## 2. Test data is configuration, not code

`data/pages.json` holds every field, label, control type and selector.
`framework/handlers.py` maps a control type to the one function that operates
it:

```python
@handler("select")
def _select_option(loc, value):
    loc.select_option(str(value))
```

The result: **a teammate adds a test case by editing JSON.** Only a genuinely
new kind of control needs Python, and that is one function. A field rename
across the application is a data edit, not a refactor — which is exactly what
made the two rebuilds affordable.

---

## 3. Negative tests that fail for one reason

The common way to write a validation test is to submit an empty form and check
an error appears. It passes, and it proves nothing: you cannot tell whether the
rule works or whether the field was simply blank.

Every case here starts from a **fully valid** form and breaks exactly one thing:

```json
{ "id": "phone_alphanumeric", "field": "phone", "value": "98765abcde",
  "expected_error": "Phone number must be exactly 10 digits" }
```

and asserts both halves — the expected message appears, **and no other field
errored**. Where a rule genuinely cascades, the data says so explicitly rather
than the guard being loosened:

```json
"also_errors": { "confirmPassword": "Confirm your password" },
"why": "an empty password cannot have a matching confirmation"
```

18 cases across 8 fields, driven entirely from `data/negative_cases.json`.

---

## 4. Two-way field-label guard

Most label checks only detect a field that disappeared. The more dangerous
change is a field quietly **added** — shipped without anyone agreeing what it
does or validating it. `framework/label_guard.py` compares both directions and
separates three outcomes:

```
MISSING  phone: expected label 'Phone Number', field not rendered
ADDED    referralCode: rendered but absent from the specification
RENAMED  email: expected 'Email Address', found 'Email'
```

The guard is itself tested — there are cases asserting it *fails* on a rename
and on an addition, because a guard nobody has seen fail is not a guard.

---

## Layout

```
framework/
  locators.py     self-healing resolution + heal log
  handlers.py     control-type registry (data-driven fills)
  base_page.py    Page Object base; pages describe, base interacts
  label_guard.py  two-way label comparison
  timeouts.py     per-test time limit
pages/            LoginPage, RegisterPage - deliberately thin
data/
  pages.json            fields, labels, control types, selectors
  negative_cases.json   valid baseline + 18 single-fault cases
demo_app/         the application under test (?drift=1 rebuilds ids)
tests/            login, happy path, negative, labels, self-healing
```

## Running it

```bash
make install        # dependencies + Chromium
make test           # the suite, with Allure results
make test-headed    # watch it in a real browser
make report         # open the Allure report
make serve          # run the demo app alone on :8100
```

Configuration is environment-driven — `BASE_URL`, `HEADLESS`, `DRIFT`,
`TEST_TIMEOUT_S`, `ACTION_TIMEOUT_MS` — so the same suite runs unchanged
locally and in CI.

## CI

`.github/workflows/ci.yml` runs on every push and pull request:

- **test** — full suite, uploads the Allure results as an artifact
- **rebuild-drill** — the suite again against a build with every id rewritten

Because the app under test is served by the suite itself, a red build is a real
defect rather than someone else's environment.

---

## Scope

This repository demonstrates the patterns. At work the same design carries a
considerably larger suite across four product modules; that code belongs to my
employer and none of it appears here — the demo app, the data and every line of
the framework were written from scratch for this repository.

MIT licensed.
