#!/usr/bin/env python3
# robot.launch.py — dome_pad on the robot: rosbridge, teleop_twist_joy, joy_watchdog
# Author: Pito Salas and Claude Code
# Version: 2
# Created: 2026-11-22
# Updated: 2026-12-01
# Open Source Under MIT license
#
# Usage:
#   bl dome_pad robot.launch.py                  # this package alone
#   bl dome_pad robot.launch.py --bluetooth true # with joy_node (BLE firmware)
#   bl dome2 pad.launch.py                       # via dome2, with control and voice
"""Start what the Yellow Pad needs to drive, all on the robot.

The pad joins Wi-Fi and publishes `/joy` through rosbridge, so these run on
the robot: driving and the dead-man button don't depend on the remote
computer.

- **rosbridge** (`rosbridge_server`, port 9090): the pad's connection to ROS,
  for `/joy` and for its ROS tab. The firmware's `ROSBRIDGE_HOST` must be
  the robot's address. **Pings are on** (every 10 s, 30 s timeout): the pad
  often leaves without closing its socket (deep sleep, reset, out of range),
  and with rosbridge's default of no pings the dead connection keeps its
  subscriptions and floods the log with "Write queue full, dropping outgoing
  message".
- **`teleop_twist_joy`** turns `/joy` into `/cmd_vel_pad`, only while button
  0 is held. It reads `config/pad.yaml`. `/cmd_vel_pad` is one of dome2's
  `twist_mux` inputs, the highest after the master stop (dome2 F14).
- **`joy_watchdog`** publishes a released `/joy` if the pad goes quiet with a
  button held, so a lost link stops the robot.

**Bluetooth is disabled.** `--bluetooth true` also starts `joy_node`, which
reads the pad as a BLE gamepad; that needs the firmware's `cyd_ble` build.
`config/pad.yaml` has `deadzone: 0.0` for it: the stock teleop launch's 0.3
deadzone would rescale the pad's exact values.

Per stack/launch_conventions.md this file starts only dome_pad's own node and
outside packages' nodes; dome2 combines it with the rest.
"""

from better_launch import BetterLaunch, launch_this


@launch_this(ui=True)
def robot_launch(bluetooth: bool = False):
    """Start rosbridge, teleop_twist_joy and joy_watchdog.

    Parameters
    ----------
    bluetooth : bool
        Also start joy_node, for a pad flashed with the BLE build.
    """
    bl = BetterLaunch()
    config = bl.find("dome_pad", "pad.yaml")
    bl.include(
        "rosbridge_server",
        "rosbridge_websocket_launch.xml",
        websocket_ping_interval="10.0",
        websocket_ping_timeout="30.0",
    )
    bl.node(
        "teleop_twist_joy",
        "teleop_node",
        "teleop_twist_joy_node",
        param_files=[config],
        remaps={"cmd_vel": "/cmd_vel_pad"},
    )
    bl.node("dome_pad", "joy_watchdog", "joy_watchdog")
    if bluetooth:
        bl.node("joy", "joy_node", "joy_node", param_files=[config])
