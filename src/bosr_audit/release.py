"""Explicit release boundaries: unavailable functions fail, never fake outputs."""

class NotReleasedError(RuntimeError):
    pass


def predict_support(*args, **kwargs):
    raise NotReleasedError(
        "The learned BRSA selector is not included in this partial preview. "
        "Supply an exported support mask to bosr_audit.audit_result instead.")


def infer_video(*args, **kwargs):
    raise NotReleasedError(
        "Endo-BOSR inference and checkpoints are not released in this package. "
        "This package audits externally produced artifacts only.")
