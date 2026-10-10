# src/evaluate.py
# WHY: Calculates Dice score, IoU, and Mean Absolute Error on Ejection Fraction.

import numpy as np


def compute_dice_score(pred_mask: np.ndarray, gt_mask: np.ndarray) -> float:
    intersection = np.sum(pred_mask * gt_mask)
    total = np.sum(pred_mask) + np.sum(gt_mask)
    if total == 0:
        return 1.0
    return (2.0 * intersection) / total


def compute_iou(pred_mask: np.ndarray, gt_mask: np.ndarray) -> float:
    intersection = np.sum(pred_mask * gt_mask)
    union = np.sum(pred_mask) + np.sum(gt_mask) - intersection
    if union == 0:
        return 1.0
    return intersection / union


def evaluate_ef_error(pred_efs: list, true_efs: list) -> dict:
    errors = np.abs(np.array(pred_efs) - np.array(true_efs))
    return {
        "mae": float(np.mean(errors)),
        "rmse": float(np.sqrt(np.mean(errors**2)))
    }
