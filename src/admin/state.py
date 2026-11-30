"""
Globaler Zustand des Admins (Session).
"""

from models import OFBData

ofb: OFBData | None = None
report: object | None = None
