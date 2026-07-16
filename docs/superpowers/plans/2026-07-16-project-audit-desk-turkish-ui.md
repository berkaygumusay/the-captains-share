# Project Audit Desk Turkish UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Translate the Project Audit Desk's user-facing shell and runtime messages into Turkish while preserving file data, stable IDs, project terms, behavior, and styling.

**Architecture:** Keep the current static HTML and vanilla JavaScript structure. Replace visible copy in place, retain internal identifiers and API data unchanged, and lock representative Turkish copy and preserved terms with static contract tests.

**Tech Stack:** HTML, browser-native JavaScript modules, Python `unittest`

## Global Constraints

- Do not add an internationalization framework, language selector, translation catalog, or runtime dependency.
- Preserve file names, paths, source previews, record values, stable IDs, command names, API routes, action identifiers, and authoritative repository content.
- Preserve the terms `Watch`, `Articles`, `Captain's Share`, `Crown Pressure`, `fixture`, `stable ID`, and Git.
- Use `tr-TR` for UI-generated time formatting.
- Do not alter layout, styling, server behavior, parsing, or executable audit behavior.

---

### Task 1: Translate and verify the static dashboard UI

**Files:**
- Modify: `tests/project_audit/test_static_contract.py`
- Modify: `tools/project_audit/static/index.html`
- Modify: `tools/project_audit/static/app.js`

**Interfaces:**
- Consumes: Existing DOM IDs, `VIEW_CONFIG`, API response fields, and action IDs.
- Produces: The same dashboard behavior with Turkish user-facing copy and `tr-TR` time formatting.

- [ ] **Step 1: Write failing Turkish-copy contract tests**

Add this test to `StaticApplicationContractTests`:

```python
def test_user_interface_copy_is_turkish_and_terms_are_preserved(self) -> None:
    for marker in (
        "Proje kontrol masası",
        "Kaptanın haritası",
        "Açık riskler",
        "Projede ara",
        "Haritayı yenile",
    ):
        self.assertIn(marker, self.html)

    for marker in (
        'toLocaleTimeString("tr-TR")',
        "Yetkili kaynak",
        "Kaynak yolunu kopyala",
        "Kayıt bulunamadı",
        "Tekrar dene",
        "Çalışma ağacı temiz",
    ):
        self.assertIn(marker, self.app)

    for preserved in ("fixture", "Git"):
        self.assertIn(preserved, self.html + self.app)

    for dynamic_source in (
        "item.label",
        "item.summary",
        "warning.message",
        "fixture.purpose",
        "record[column.key]",
    ):
        self.assertIn(dynamic_source, self.app)
```

Update the semantic shell marker from `aria-label="Primary navigation"` to
`aria-label="Ana gezinme"`, because this accessibility label is also visible
to assistive technology.

- [ ] **Step 2: Run the focused test and verify RED**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract -v
```

Expected: FAIL because the required Turkish shell and runtime strings are not present.

- [ ] **Step 3: Translate `index.html` copy in place**

Translate the document title suffix, skip link, navigation groups and views,
connection label, heading, search controls, refresh/loading copy, evidence
drawer labels, close-button accessibility labels, search placeholder, and
initial search instructions. Keep `The Captain's Share` unchanged and set
`<html lang="tr">`.

Required representative mappings include:

```text
Project Audit Desk → Proje Kontrol Masası
Captain's chart → Kaptanın haritası
Passage plan → İlerleme planı
Open risks → Açık riskler
Files & contents → Dosyalar ve içerikleri
Tests & audits → Testler ve denetimler
Search → Ara
Refresh chart → Haritayı yenile
```

- [ ] **Step 4: Translate `app.js` copy in place**

Translate only authored UI strings. Keep values sourced from API objects such
as `item.label`, `item.summary`, `warning.message`, record values, fixture
contents, paths, branch names, and command output unchanged. Use:

```javascript
new Date(overview.generated_at).toLocaleTimeString("tr-TR")
```

Translate generated states consistently:

```text
unknown → bilinmiyor
clean → temiz
working changes → çalışma değişiklikleri
passed → geçti (display comparison only; do not change API value checks)
Running → Çalışıyor
Starting → Başlatılıyor
Waiting for output → Çıktı bekleniyor
```

Do not change `final.state !== "passed"`, action IDs, API URLs, view keys,
CSS classes, or record keys.

- [ ] **Step 5: Run focused and complete tests**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: both commands exit `0`; the focused package passes and the complete suite reports no failures or errors.

- [ ] **Step 6: Verify the live dashboard and static boundaries**

Run:

```bash
curl -fsS http://127.0.0.1:8765/ | rg 'Kaptanın haritası|Haritayı yenile'
curl -fsS http://127.0.0.1:8765/app.js | rg 'toLocaleTimeString\("tr-TR"\)|Yetkili kaynak|Tekrar dene'
git diff --check
```

Expected: both `curl` commands print all requested Turkish markers and `git diff --check` exits `0`.

- [ ] **Step 7: Commit the translation**

```bash
git add tests/project_audit/test_static_contract.py tools/project_audit/static/index.html tools/project_audit/static/app.js
git commit -m "feat: translate project audit desk UI"
```
