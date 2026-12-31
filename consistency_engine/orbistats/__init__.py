"""Adapter for the documented Orbistats customer feed. Not an official SDK."""
from .client import FeedClient
from .source import OrbistatsSource, to_record

__all__ = ["FeedClient", "OrbistatsSource", "to_record"]
