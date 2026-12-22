# Website QA Auditor

An offline static HTML quality gate for generated and migrated websites. It finds broken local links and fragment targets, missing titles or language attributes, duplicate IDs, and missing image alt attributes.

## Run
Requires Python 3.10+; no dependencies.
```bash
python3 qa.py ./dist
python3 -m unittest discover -s tests
```
Outputs JSON and exits nonzero on issues or an empty site. Suitable for CI after an Astro or other static-site build. External links are deliberately ignored, and no network requests are made.

## Scope
This is a static check, not a browser-based WCAG audit. Empty alt attributes are allowed for decorative images. URLs must map to actual static files or directory index.html pages; dynamic routing, JavaScript-rendered content, and server rewrites are outside scope.

## Regression coverage
Directory index links are resolved before checking the final site boundary. Escaping symlinks and malformed paths are reported; encoded fragment identifiers are supported. The tests use isolated temporary directories and never make network requests.
