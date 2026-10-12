"""Flag frames whose boundary is likely unreliable. Flags are hints, never silent corrections."""

from __future__ import annotations

from cardiosight.models import FrameTrace


def flag_frames(traces: list[FrameTrace]) -> list[FrameTrace]:
    """Return the traces with ``flag`` set where review is needed.

    Signals: spikes in the cavity-area curve, implausible shape (for example convexity or aspect
    ratio out of range) and, later, disagreement under test-time augmentation.
    """
    raise NotImplementedError
