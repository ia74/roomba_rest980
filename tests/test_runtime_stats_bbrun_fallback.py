"""Lifetime totals (time/area) must work when rest980 reports them in ``bbrun``.

Local-only rest980 on e.g. a Roomba i7 (firmware v2.4.17) has no
``runtimeStats`` key; hr/min/sqft live in ``bbrun``. Before the fix the
Total Time sensor reported 0, Total Area was unknown and the legacy
``total_time``/``total_area`` attributes were "n-a"/None.
"""

import _ha_stub_setup  # noqa: F401  (import for side effects: registers HA stubs)

from custom_components.roomba_rest980.const import (
    get_runtime_stats,
    runtime_sqft_to_m2,
)
from custom_components.roomba_rest980.sensor import RoombaTotalArea, RoombaTotalTime

# Real payload from a Roomba i7 (R980020, v2.4.17-138), trimmed.
I7_LOCAL = {"bbrun": {"hr": 831, "min": 13, "sqft": 3132, "nScrubs": 1029}}


class FakeCoordinator:
    def __init__(self, data):
        self.data = data


class FakeEntry:
    unique_id = "test_entry"


def _make(cls, data):
    entity = cls(FakeCoordinator(data), FakeEntry())
    entity._handle_coordinator_update()
    return entity


def test_runtime_stats_falls_back_to_bbrun():
    assert get_runtime_stats(I7_LOCAL)["hr"] == 831


def test_runtime_stats_prefers_runtime_stats_when_present():
    data = {"runtimeStats": {"hr": 1, "min": 2, "sqft": 3}, **I7_LOCAL}
    assert get_runtime_stats(data) == {"hr": 1, "min": 2, "sqft": 3}


def test_runtime_stats_handles_missing_data():
    assert get_runtime_stats(None) == {}
    assert get_runtime_stats({}) == {}
    assert get_runtime_stats({"bbrun": "n-a"}) == {}


def test_total_time_sensor_uses_bbrun():
    assert _make(RoombaTotalTime, I7_LOCAL).native_value == 831 * 60 + 13


def test_total_time_sensor_unknown_when_missing():
    assert _make(RoombaTotalTime, {}).native_value is None


def test_total_area_sensor_converts_to_square_metres():
    # 3132 (x100 sq ft) -> ~29096 m2, same factor as the legacy attribute.
    assert _make(RoombaTotalArea, I7_LOCAL).native_value == 29097


def test_sqft_conversion_rejects_non_numeric():
    assert runtime_sqft_to_m2("n-a") is None
    assert runtime_sqft_to_m2(None) is None
    assert runtime_sqft_to_m2(True) is None
