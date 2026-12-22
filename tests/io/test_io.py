"""Unit tests for DICOM and video loop loaders using synthetic data."""

from pathlib import Path

import cv2
import numpy as np
import pydicom
import pytest
from pydicom.dataset import Dataset, FileDataset, FileMetaDataset
from pydicom.sequence import Sequence
from pydicom.uid import ExplicitVRLittleEndian, UltrasoundMultiFrameImageStorage, generate_uid

from cardiosight.io import load_dicom_loop, load_video_loop
from cardiosight.io.dicom import read_us_calibration
from cardiosight.models import View


def _make_synthetic_dicom(path: Path, *, with_us_region: bool = True) -> Path:
    file_meta = FileMetaDataset()
    file_meta.MediaStorageSOPClassUID = UltrasoundMultiFrameImageStorage
    file_meta.MediaStorageSOPInstanceUID = generate_uid()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian

    ds = FileDataset(str(path), {}, file_meta=file_meta, preamble=b"\0" * 128)
    ds.SOPClassUID = UltrasoundMultiFrameImageStorage
    ds.SOPInstanceUID = file_meta.MediaStorageSOPInstanceUID
    ds.Modality = "US"
    ds.Rows = 32
    ds.Columns = 40
    ds.NumberOfFrames = 5
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.BitsAllocated = 8
    ds.BitsStored = 8
    ds.HighBit = 7
    ds.PixelRepresentation = 0
    ds.FrameTime = "40.0"  # 40 ms -> 25 fps

    pixels = np.zeros((5, 32, 40), dtype=np.uint8)
    pixels[:, 8:24, 10:30] = 180
    ds.PixelData = pixels.tobytes()

    if with_us_region:
        region = Dataset()
        region.RegionSpatialFormat = 1
        region.RegionDataType = 1
        region.RegionFlags = 0
        region.RegionLocationMinX0 = 0
        region.RegionLocationMinY0 = 0
        region.RegionLocationMaxX1 = 39
        region.RegionLocationMaxY1 = 31
        region.PhysicalUnitsXDirection = 3  # centimetres
        region.PhysicalUnitsYDirection = 3  # centimetres
        region.PhysicalDeltaX = 0.03  # 0.3 mm/px
        region.PhysicalDeltaY = 0.015  # 0.15 mm/px
        ds.SequenceOfUltrasoundRegions = Sequence([region])

    pydicom.dcmwrite(path, ds, enforce_file_format=True)
    return path


def test_load_dicom_with_calibration(tmp_path: Path) -> None:
    dcm_path = _make_synthetic_dicom(tmp_path / "calibrated.dcm", with_us_region=True)
    loop = load_dicom_loop(dcm_path, View.A4C)

    assert loop.view == View.A4C
    assert loop.frames.shape == (5, 32, 40)
    assert loop.frames.dtype == np.uint8
    assert loop.fps == pytest.approx(25.0)
    assert loop.calib is not None
    assert loop.calib.source == "dicom"
    assert loop.calib.mm_per_px_x == pytest.approx(0.3)
    assert loop.calib.mm_per_px_y == pytest.approx(0.15)


def test_load_dicom_without_us_region(tmp_path: Path) -> None:
    dcm_path = _make_synthetic_dicom(tmp_path / "uncalibrated.dcm", with_us_region=False)
    loop = load_dicom_loop(dcm_path, View.A2C)

    assert loop.view == View.A2C
    assert loop.frames.shape == (5, 32, 40)
    assert loop.calib is None


def test_read_us_calibration_ignores_non_cm_units() -> None:
    ds = Dataset()
    region = Dataset()
    region.PhysicalUnitsXDirection = 7  # cm/sec, not spatial cm
    region.PhysicalUnitsYDirection = 3
    region.PhysicalDeltaX = 0.05
    region.PhysicalDeltaY = 0.05
    ds.SequenceOfUltrasoundRegions = Sequence([region])

    assert read_us_calibration(ds) is None


def test_load_video_loop(tmp_path: Path) -> None:
    avi_path = tmp_path / "synthetic.avi"
    writer = cv2.VideoWriter(str(avi_path), cv2.VideoWriter_fourcc(*"MJPG"), 20.0, (64, 48))
    for i in range(6):
        writer.write(np.full((48, 64, 3), i * 30, dtype=np.uint8))
    writer.release()

    loop = load_video_loop(avi_path, View.A4C)

    assert loop.view == View.A4C
    assert loop.frames.shape == (6, 48, 64)
    assert loop.frames.dtype == np.uint8
    assert loop.fps == pytest.approx(20.0)
    assert loop.calib is None
