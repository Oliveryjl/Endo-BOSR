# Endo-BOSR · Research Preview

**Optimizing where to generate for causal surgical video restoration.**

Endo-BOSR distinguishes instrument **occupancy** from **restoration support**:
localizing an occlusion does not, by itself, determine which observed pixels
may be replaced. The research combines boundary evidence and causal history
to control support, with observation retained outside the authorized region.

![Selected redacted architecture preview](docs/media/architecture-preview.webp)

## Release status

This is a **partial research preview**, not the complete model release.

| Included | Reserved / not included |
| --- | --- |
| Responsive project page in `docs/` | Full manuscript and supplementary PDF |
| One low-resolution matched visual pair | Complete figures, tables and editable artwork |
| Offline result-contract auditing tools | Learned BRSA predictor and support optimizer |
| Declared temporal-trace checks | Reconstruction model and inference pipeline |
| Tests and a release-file inventory | Training code, checkpoints, private videos and splits |

The public Python code was written as an independent artifact-auditing layer.
It **does not implement or reproduce the research model**. Reserved API names
raise `NotReleasedError`; no weights are embedded or downloaded. There is no
promised release date.

### 🔒 Locked / release pending

The project page marks the BRSA/reconstruction and full-paper panels with a
padlock and a **source not released** preview. The dimmed lines are decorative
placeholders, not concealed source code. Locked means the implementation or
artifact is **absent from this repository**, not password-protected or encrypted.
Any file actually uploaded to a public repository remains publicly readable.

## View the project page

Open `docs/index.html` directly in a modern browser. The page uses local assets
and no analytics, web fonts, third-party scripts, accounts or upload endpoints.
It can also be served as a static site from `docs/`.

The page's mask visualization uses manually authored geometry. It is not a
learned support map, optimization demo or clinical image.

## Run the public code

Python 3.10+ is sufficient; the JSON example and tests have no external dependencies.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
bosr-audit images --observed examples/observed.json --restored examples/restored.json --occupancy examples/occupancy.json --support examples/support.json
bosr-audit trace --current 12 --evidence 9 10 11 12
python tools/check_release.py
```

Without installation, set `PYTHONPATH=src` and use `python -m bosr_audit.cli`
in place of `bosr-audit`. For real lossless image artifacts, install the optional
reader with `python -m pip install -e ".[images]"`.

### What the audit checks

- Supplied binary support contains every supplied occupied pixel.
- Every RGB value outside the supplied support matches the observed image exactly.
- Reported temporal indices are ordered, contain the current index and include no future index.

Exit status is `0` for passing contracts, `2` for a failed contract or invalid
input. Masks must be single-channel `0/255`; RGB images must have equal sizes.
The reader never silently thresholds masks, resizes frames or converts channels.
All-support masks are reported as a vacuous outside-support test.

An artifact audit does not establish anatomical accuracy, a correct support
boundary, causal behavior of an inaccessible network, or agreement with paper
benchmarks. The small JSON fixture is an engineering test, not medical data.

## Layout

```text
docs/                 Static research preview; redacted raster media only
src/bosr_audit/       Artifact / trace checks and unavailable-model API boundary
examples/             Tiny nonmedical JSON fixture
tests/                Contract, input-validation and CLI tests
tools/                Release-file inventory and site-controller checks
RELEASE_SCOPE.md       Disclosure limits and asset provenance
release-assets.json   Three derivative-image checksums
release-files.json    Exact public-package inventory
```

## Research context

The project studies support-controlled surgical video restoration using current
and past evidence. In-house spinal endoscopy videos contributed to fine-tuning
as one training source; those videos are not redistributed. The single paired
example on this page is a separate endoscopic illustration with a synthetic
occlusion, taken from the author-supplied manuscript's qualitative comparison.
It is not a new run of this public toolkit.

## Licensing and attribution

New public code is MIT-licensed; **clinical imagery and manuscript-derived
figures are excluded from that license**. See [release scope](RELEASE_SCOPE.md).
No third-party neural implementation or weights are vendored. This preview is
not a clinical device; synthesized tissue must not be treated as observed anatomy.
