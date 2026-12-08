"""Independent checks of exported artifacts. No selector or compositor here."""
from dataclasses import asdict, dataclass
from typing import Sequence


@dataclass(frozen=True)
class Raster:
    width: int
    height: int
    channels: int
    values: tuple[int, ...]

    def __post_init__(self):
        if any(type(v) is not int or v < 1 for v in
               (self.width, self.height, self.channels)):
            raise ValueError("Raster dimensions must be positive integers")
        if not isinstance(self.values, tuple):
            raise ValueError("Raster values must be an immutable tuple")
        if len(self.values) != self.width * self.height * self.channels:
            raise ValueError("Raster sample count does not match dimensions")
        if any(type(v) is not int or not 0 <= v <= 255 for v in self.values):
            raise ValueError("Expected unsigned 8-bit integer samples")


@dataclass(frozen=True)
class AuditResult:
    pixels: int
    occupancy_pixels: int
    support_pixels: int
    extra_support_pixels: int
    outside_support_pixels: int
    occupancy_not_authorized: int
    changed_outside_support: int
    max_outside_channel_error: int

    @property
    def passed(self) -> bool:
        return not (self.occupancy_not_authorized or self.changed_outside_support)

    def to_dict(self):
        return {**asdict(self), "passed": self.passed,
                "outside_test_vacuous": self.outside_support_pixels == 0,
                "scope": "artifact contracts only; not anatomical or model validation"}


def _binary_mask(mask: Raster, shape: tuple[int, int]):
    if (mask.width, mask.height) != shape or mask.channels != 1:
        raise ValueError("Masks must be single-channel and match the RGB images")
    if any(value not in (0, 255) for value in mask.values):
        raise ValueError("Masks must contain exactly 0 or 255; no silent thresholding")
    return tuple(value == 255 for value in mask.values)


def audit_result(observed: Raster, restored: Raster,
                 occupancy: Raster, support: Raster) -> AuditResult:
    """Check occupancy containment and exact identity outside supplied support.

    Input support is an EXPORTED artifact, never estimated by this toolkit.
    Use lossless RGB inputs; lossy encodings can legitimately fail exact identity.
    This check cannot establish if the support itself is scientifically correct.
    """
    if observed.channels != 3 or restored.channels != 3:
        raise ValueError("Observed and restored rasters must be RGB")
    if (observed.width, observed.height) != (restored.width, restored.height):
        raise ValueError("Image dimensions differ; automatic resizing is forbidden")
    shape = observed.width, observed.height
    occupied = _binary_mask(occupancy, shape)
    authorized = _binary_mask(support, shape)
    changed = 0
    maximum = 0
    for pixel, allowed in enumerate(authorized):
        if allowed:
            continue
        offset = 3 * pixel
        errors = [abs(observed.values[offset + c] - restored.values[offset + c])
                  for c in range(3)]
        maximum = max(maximum, *errors)
        changed += int(any(errors))
    return AuditResult(
        pixels=len(authorized), occupancy_pixels=sum(occupied),
        support_pixels=sum(authorized),
        extra_support_pixels=sum(s and not m for m, s in zip(occupied, authorized)),
        outside_support_pixels=sum(not s for s in authorized),
        occupancy_not_authorized=sum(m and not s for m, s in zip(occupied, authorized)),
        changed_outside_support=changed, max_outside_channel_error=maximum)


def audit_timeline(current_index: int, evidence_indices: Sequence[int]) -> dict:
    """Validate a declared current-and-past trace, not the hidden model graph."""
    if type(current_index) is not int or current_index < 0:
        raise ValueError("current_index must be a nonnegative integer")
    if not evidence_indices:
        raise ValueError("Evidence trace cannot be empty")
    if any(type(i) is not int or i < 0 for i in evidence_indices):
        raise ValueError("Evidence indices must be nonnegative integers")
    if any(a >= b for a, b in zip(evidence_indices, evidence_indices[1:])):
        raise ValueError("Evidence must be strictly increasing, without duplicates")
    future = [i for i in evidence_indices if i > current_index]
    return {"current_index": current_index, "evidence_indices": list(evidence_indices),
            "future_indices": future, "current_present": current_index in evidence_indices,
            "passed": not future and current_index in evidence_indices,
            "scope": "declared trace only; not a proof of neural causality"}
