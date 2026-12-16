"""Shared dashboard data instance loaded once per server process."""

from __future__ import annotations

import data_loader as dl

DATA = dl.load_dashboard()

__all__ = ["DATA"]
