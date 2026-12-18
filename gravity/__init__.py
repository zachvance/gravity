"""Gravity: a small, fast N-body gravity simulation drawn with Matplotlib."""

from .config import Settings
from .sim import Simulation, generate

__all__ = ["Settings", "Simulation", "generate"]
__version__ = "2.0.0"
