"""Unit tests for analysis service."""
import pytest
from optimizer.services.analysis_service import get_sheet_config, build_dashboard_context


def test_get_sheet_config_returns_five_keys():
    config = get_sheet_config()
    assert "installations" in config
    assert "demand" in config
    assert "prices" in config
    assert "optimization" in config
    assert "helpful_reports" in config
    assert all(isinstance(v, str) for v in config.values())


def test_build_dashboard_context_flat_integers():
    context = {
        "rule_results": {"azure_payg_count": 10, "retired_count": 5},
        "license_metrics": {"total_demand_quantity": 100},
    }
    out = build_dashboard_context(context)
    assert out["azure_payg_count"] == 10
    assert out["retired_count"] == 5
    assert out["total_demand_quantity"] == 100
    assert out.get("title") == "Results & Dashboard"


def test_build_dashboard_context_handles_missing():
    context = {"rule_results": {}, "license_metrics": {}}
    out = build_dashboard_context(context)
    assert out["azure_payg_count"] == 0
    assert out["retired_count"] == 0
    assert out["total_demand_quantity"] == 0
