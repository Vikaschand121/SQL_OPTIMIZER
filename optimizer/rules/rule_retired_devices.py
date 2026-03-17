"""
Rule 2: Software installations on retired devices.

Identifies devices marked as retired in CMDB but still reporting software
installations. Expects normalized column names including install_status.
"""
import logging

import pandas as pd

logger = logging.getLogger(__name__)

COL_INSTALL_STATUS = "install_status"
RETIRED_STATUS = "retired"


def find_retired_devices_with_installations(
    installation_df: pd.DataFrame,
    retired_status: str = RETIRED_STATUS,
) -> pd.DataFrame:
    """
    Identify installations on devices marked as retired.
    """
    status_col = None
    for c in installation_df.columns:
        if c.replace(" ", "_").lower() == "install_status":
            status_col = c
            break
    if status_col is None:
        raise ValueError("Column 'install_status' not found for Rule 2")

    logger.info("Applying rule: Software installations on retired devices")

    retired = (
        installation_df[
            installation_df[status_col].astype(str).str.strip().str.lower() == retired_status.lower()
        ]
        .copy()
    )

    logger.info("Total retired devices with software installations: %s", len(retired))
    return retired
