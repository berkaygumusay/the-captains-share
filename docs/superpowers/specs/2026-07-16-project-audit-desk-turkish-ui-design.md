# Project Audit Desk Turkish UI Design

## Scope

Translate the Project Audit Desk's user-interface copy directly in the existing
HTML and JavaScript files. Do not add an internationalization framework,
language selector, translation catalog, or new runtime dependency.

## Translation boundary

Translate navigation labels, headings, buttons, instructions, loading and empty
states, status labels, notifications, and error messages into Turkish.

Preserve without translation:

- file names, paths, source previews, record values, and stable IDs;
- project and technical terms including `Watch`, `Articles`, `Captain's Share`,
  `Crown Pressure`, `fixture`, `stable ID`, and Git;
- command names, API routes, and action identifiers;
- authoritative content read from repository documents and data files.

Use `tr-TR` for UI-generated time formatting. Do not alter layout, styling,
server behavior, repository parsing, or executable audit behavior.

## Implementation

Edit visible static copy in `tools/project_audit/static/index.html` and visible
runtime copy in `tools/project_audit/static/app.js`. Keep internal view keys,
CSS classes, API field names, and JavaScript identifiers unchanged.

Update static contract tests only where they assert intentionally translated
copy. Add focused assertions for representative Turkish navigation, action,
status, and error text while retaining the existing functional contracts.

## Verification

- Run the Project Audit Desk test package.
- Run the complete Python test suite.
- Load the dashboard from its localhost server and verify the main views.
- Confirm that preserved terms and source data remain unchanged.
- Confirm that no visual or behavioral regression was introduced.
