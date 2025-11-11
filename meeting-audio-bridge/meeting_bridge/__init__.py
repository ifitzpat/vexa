"""
Meeting Audio Bridge - Two-way audio access for Teams and Google Meet
"""

__version__ = "0.1.0"

from .bot import MeetingBot, Platform
from .signaling import SignalingServer

__all__ = ["MeetingBot", "Platform", "SignalingServer"]
