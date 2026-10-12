"""Step 1: load loops from DICOM or video files (owner: Umair)."""

from cardiosight.io.dicom import load_dicom_loop
from cardiosight.io.video import load_video_loop

__all__ = ["load_dicom_loop", "load_video_loop"]
