#!/usr/bin/env python3
# joy_watchdog — ROS-free core of joy_watchdog: when a silent /joy needs a release
# Author: Pito Salas and Claude Code
# Version: 1
# Created: 2026-12-01
# Updated: 2026-12-01
# Open Source Under MIT license
"""Decides when the pad has gone quiet with a button still held.

The pad publishes `/joy` over Wi-Fi, through rosbridge. While an arrow or key
is held it repeats the message every 100 ms (`JOY_REPEAT_MS` in the
firmware); when nothing is held it sends nothing. So **silence after a
message with a button held means the link was lost**, not that the user let
go, and `teleop_twist_joy` would never hear the release.

`JoyWatchdog.note_joy` records each `/joy` message; `is_release_due` returns
True once, `timeout_s` after the last message that had a button held. The
node then publishes a released `/joy`. That released message comes back
through `note_joy` like any other and leaves the watchdog idle.
"""

from collections.abc import Sequence


class JoyWatchdog:
    """Tracks the last `/joy` message that had a button held."""

    def __init__(self, timeout_s: float):
        if timeout_s <= 0:
            raise ValueError(f"timeout_s must be positive, got {timeout_s}")
        self.timeout_s = timeout_s
        self.last_held_s: float | None = None

    def note_joy(self, buttons: Sequence[int], now_s: float) -> None:
        """`now_s` is a monotonic time in seconds."""
        self.last_held_s = now_s if any(buttons) else None

    def is_release_due(self, now_s: float) -> bool:
        """True once per silence; the caller must then publish the release."""
        if self.last_held_s is None or now_s - self.last_held_s < self.timeout_s:
            return False
        self.last_held_s = None
        return True
