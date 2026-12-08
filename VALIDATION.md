# Public preview validation

Checked on 2026-12-08 with Python 3.12 and Node.js 24.

- 30 standard-library unit tests: containment, exact preservation, invalid
  dimensions/channels/masks, sample ranges, temporal order/future indices,
  explicit unavailable APIs, the JSON fixture and CLI exit codes.
- Site-source checks: three layers, three release panels, 720 schematic cell
  states, local resource paths, unique element IDs and image semantics.
- Locked-preview contract: the audit panel stays open; model and full-artifact
  panels display an explicit unreleased state with decorative placeholders,
  not hidden source. Reserved Python APIs still raise NotReleasedError.
- Browser review at desktop size and a 390 × 844 viewport: image loading,
  schematic changes, release tabs, keyboard Home navigation, the scope page
  and absence of console warnings/errors. No horizontal page overflow was
  observed at the narrow viewport.
- Disclosure review: exactly three flattened raster assets; the complete upper
  architecture region, attention internals and in-house thumbnail frames are
  physically omitted/replaced. No full paper, editable figure, research model,
  checkpoint or raw training data is present.
- `tools/check_release.py` checks the exact allowlisted inventory, asset hashes,
  public-file hashes and a limited set of path/credential patterns.

These checks cover the preview package only. They are not a reproduction of
paper metrics, a model evaluation, a clinical validation or a comprehensive
security/rights audit.

After a legitimate source edit, inspect the diff and then regenerate the
inventory with `python tools/check_release.py --seal`. Never reseal unexpected
research files merely to make the check pass.
