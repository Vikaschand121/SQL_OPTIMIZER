"""
Rule 1: Azure BYOL → PAYG Optimization.

Identifies SQL Server installations in Azure environments eligible to switch
from BYOL to PAYG. Expects normalized (snake_case) column names.
"""
import logging
from typing import List, Optional

import pandas as pd

logger = logging.getLogger(__name__)

# Column name variants (normalizer may produce different names)
COL_HOSTING = "u_hosting_zone"
COL_INVENTORY_STATUS = "inventory_status_standard"
COL_IGNORE_USAGE = "ignore_usage"
COL_NO_LICENSE_REQUIRED = "no_license_required_(product)"

DEFAULT_TARGET_ZONES = ["Public Cloud", "Private Cloud AVS", "Private Cloud"]
EXCLUDED_STATUS = "License included"


def find_azure_payg_candidates(
    installation_df: pd.DataFrame,
    target_zones: Optional[List[str]] = None,
    excluded_status: str = EXCLUDED_STATUS,
) -> pd.DataFrame:
    """
    Identify Azure devices eligible for BYOL → PAYG migration.

    Condition (per spec):
    - u_hosting_zone IN (Public Cloud, Private Cloud AVS, Private Cloud)
    - Inventory status standard != "License included"
    - ignore_usage != 0  -> in existing script it's ignore_usage == 0 (do not ignore)
    - no_license_required (product) != 1

    We follow the existing rule script: ignore_usage == 0 (usage is not ignored).
    """
    if target_zones is None:
        target_zones = DEFAULT_TARGET_ZONES

    required = [COL_HOSTING, COL_INVENTORY_STATUS, COL_IGNORE_USAGE]
    # Allow no_license_required / no_liscence_required (product)
    no_lic_col = None
    for c in installation_df.columns:
        c_lower = c.lower()
        if "no_license" in c_lower or "no_liscence" in c_lower:
            no_lic_col = c
            break
    if no_lic_col is None and "no_license_required_product" in installation_df.columns:
        no_lic_col = "no_license_required_product"
    if no_lic_col is None and "no_license_required_(product)" in installation_df.columns:
        no_lic_col = "no_license_required_(product)"

    for col in required:
        if col not in installation_df.columns:
            raise ValueError(f"Required column missing for Rule 1: {col}")
    if no_lic_col is None:
        raise ValueError("Required column missing for Rule 1: no_license_required (or variant)")

    logger.info("Applying Azure PAYG eligibility rule...")

    mask = (
        (installation_df[COL_HOSTING].astype(str).str.strip().isin(target_zones))
        & (installation_df[COL_INVENTORY_STATUS].astype(str).str.strip() != excluded_status)
        & (installation_df[COL_IGNORE_USAGE].fillna(1).astype(int) == 0)
        & (installation_df[no_lic_col].fillna(0).astype(int) != 1)
    )
    filtered_df = installation_df.loc[mask].copy()

    logger.info("Total BYOL → PAYG candidates found: %s", len(filtered_df))
    return filtered_df
