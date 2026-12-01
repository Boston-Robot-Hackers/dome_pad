#!/usr/bin/env python3
# joy_watchdog_node — ROS node: releases /joy when the pad goes quiet mid-press
# Author: Pito Salas and Claude Code
# Version: 1
# Created: 2026-12-01
# Updated: 2026-12-01
# Open Source Under MIT license
"""Runs on the robot. Subscribes to `/joy` (`sensor_msgs/Joy`), which the pad
publishes through rosbridge, and publishes a released `/joy` (all axes zero,
no buttons) when the messages stop while a button is held. `teleop_twist_joy`
then sees the dead-man button released and stops the robot, so a lost Wi-Fi
link can't leave it driving.

Parameter `timeout_s` (default 0.5): how long `/joy` may be silent with a
button held. The decision is in `dome_pad.joy_watchdog`.

    bl dome_pad robot.launch.py
"""

import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Joy

from dome_pad.joy_watchdog import JoyWatchdog

DEFAULT_TIMEOUT_S = 0.5
CHECK_PERIOD_S = 0.05


class JoyWatchdogNode(Node):
    def __init__(self):
        super().__init__("joy_watchdog")
        timeout_s = self.declare_parameter("timeout_s", DEFAULT_TIMEOUT_S).value
        self.watchdog = JoyWatchdog(timeout_s)
        self.axis_count = 0
        self.button_count = 0
        self.joy_pub = self.create_publisher(Joy, "/joy", 10)
        self.create_subscription(Joy, "/joy", self.on_joy, 10)
        self.create_timer(CHECK_PERIOD_S, self.check)
        self.get_logger().info(f"Ready: releases /joy after {timeout_s} s of silence")

    def on_joy(self, msg: Joy) -> None:
        self.axis_count = len(msg.axes)
        self.button_count = len(msg.buttons)
        self.watchdog.note_joy(msg.buttons, time.monotonic())

    def check(self) -> None:
        if not self.watchdog.is_release_due(time.monotonic()):
            return
        self.get_logger().warning("/joy went quiet with a button held: releasing")
        release = Joy(axes=[0.0] * self.axis_count, buttons=[0] * self.button_count)
        release.header.stamp = self.get_clock().now().to_msg()
        self.joy_pub.publish(release)


def main() -> None:
    rclpy.init()
    node = JoyWatchdogNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        node.get_logger().info("Stopped")
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
