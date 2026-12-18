#!/usr/bin/env python3
# conftest — fake ROS 2 modules so the tests run without a ROS install
# Author: Pito Salas and Claude Code
# Version: 2
# Created: 2026-11-22
# Updated: 2026-12-01
# Open Source Under MIT license
"""Installs minimal fake `rclpy`, `sensor_msgs.msg`, `std_msgs.msg` and
`dome_mission_msgs.msg` modules
before any test imports `dome_pad.pad_buttons_node`. The fake `Node` records
what the node creates: its publishers (each a `Mock`), its subscription
callbacks, keyed by topic, and its timer callbacks, so a test can call a
callback and check what was published. `declare_parameter` returns the
default. If real rclpy is installed (on the robot or the VM), it's used
instead and only the node tests that need the fake are skipped.
"""

import sys
from dataclasses import dataclass, field
from types import ModuleType
from unittest.mock import Mock


class FakeNode:
    def __init__(self, name: str):
        self.node_name = name
        self.publishers_by_topic: dict[str, Mock] = {}
        self.callbacks_by_topic: dict = {}
        self.timer_callbacks: list = []
        self.logger = Mock()
        self.clock = Mock()

    def create_publisher(self, msg_type, topic: str, qos_depth: int) -> Mock:
        publisher = Mock()
        self.publishers_by_topic[topic] = publisher
        return publisher

    def create_subscription(self, msg_type, topic: str, callback, qos_depth: int):
        self.callbacks_by_topic[topic] = callback
        return Mock()

    def create_timer(self, period_s: float, callback) -> Mock:
        self.timer_callbacks.append(callback)
        return Mock()

    def declare_parameter(self, name: str, default_value) -> Mock:
        return Mock(value=default_value)

    def get_logger(self) -> Mock:
        return self.logger

    def get_clock(self) -> Mock:
        return self.clock


@dataclass
class FakeJoy:
    axes: list[float] = field(default_factory=list)
    buttons: list[int] = field(default_factory=list)
    header: Mock = field(default_factory=Mock, compare=False)


@dataclass
class FakeString:
    data: str = ""


@dataclass
class FakeIntentMsg:
    name: str = ""
    source: str = ""
    label: str = ""
    map_name: str = ""


def install_module(name: str, **attributes) -> None:
    module = ModuleType(name)
    for attribute_name, value in attributes.items():
        setattr(module, attribute_name, value)
    sys.modules[name] = module


def install_fake_ros() -> None:
    install_module("rclpy", init=Mock(), spin=Mock(), try_shutdown=Mock(), ok=Mock())
    install_module(
        "rclpy.executors",
        ExternalShutdownException=type("ExternalShutdownException", (Exception,), {}),
    )
    install_module("rclpy.node", Node=FakeNode)
    install_module("sensor_msgs")
    install_module("sensor_msgs.msg", Joy=FakeJoy)
    install_module("std_msgs")
    install_module("std_msgs.msg", String=FakeString)
    install_module("dome_mission_msgs")
    install_module("dome_mission_msgs.msg", Intent=FakeIntentMsg)


try:
    import rclpy  # noqa: F401

    HAS_REAL_ROS = True
except ModuleNotFoundError:
    HAS_REAL_ROS = False
    install_fake_ros()
