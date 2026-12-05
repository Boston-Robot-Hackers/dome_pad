#!/usr/bin/env python3
# remote.launch.py — dome_pad on the remote computer: pad_buttons
# Author: Pito Salas and Claude Code
# Version: 3
# Created: 2026-11-22
# Updated: 2026-12-01
# Open Source Under MIT license
#
# Usage:
#   bl dome_pad remote.launch.py                     # this package alone
#   bl dome2 station.launch.py                       # with the LLM node and map view
"""Start `pad_buttons` on the remote computer (the VM).

`pad_buttons` turns pad key presses on `/joy` into a question on
`/voice/llm_text`, which dome_voice's `llm_node` answers (Joke), or an intent
on `/intent` for dome_control (Status). Without `llm_node` running, Joke goes
unanswered.

rosbridge, which the pad connects to, runs on the robot (`robot.launch.py`).

Per stack/launch_conventions.md this file starts only dome_pad's own node;
dome2 combines it with dome_voice.
"""

from better_launch import BetterLaunch, launch_this


@launch_this(ui=True)
def remote_launch():
    """Start pad_buttons. Takes no arguments."""
    bl = BetterLaunch()
    bl.node("dome_pad", "pad_buttons", "pad_buttons")
