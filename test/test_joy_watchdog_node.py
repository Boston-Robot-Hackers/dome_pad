#!/usr/bin/env python3
# test_joy_watchdog_node — the node publishes a released /joy after a silence
# Author: Pito Salas and Claude Code
# Version: 1
# Created: 2026-12-01
# Updated: 2026-12-01
# Open Source Under MIT license
"""Uses conftest's fake rclpy, so it runs without a ROS graph. Skipped where
real rclpy is installed, because the fake node is what records publishers."""

from unittest.mock import Mock

import pytest
from conftest import HAS_REAL_ROS
from rclpy.executors import ExternalShutdownException

from dome_pad import joy_watchdog_node

pytestmark = pytest.mark.skipif(HAS_REAL_ROS, reason="needs conftest's fake rclpy")

DRIVING = joy_watchdog_node.Joy(axes=[0.0, 0.4], buttons=[1, 0, 0, 0])
RELEASED = joy_watchdog_node.Joy(axes=[0.0, 0.0], buttons=[0, 0, 0, 0])
LATER_S = joy_watchdog_node.DEFAULT_TIMEOUT_S + 0.1


@pytest.fixture
def clock(monkeypatch):
    """A settable stand-in for time.monotonic, starting at 0."""
    now = Mock(return_value=0.0)
    monkeypatch.setattr(joy_watchdog_node.time, "monotonic", now)
    return now


@pytest.fixture
def node(clock):
    return joy_watchdog_node.JoyWatchdogNode()


def run_timer(node) -> None:
    (check,) = node.timer_callbacks
    check()


def test_silence_while_driving_publishes_one_released_joy(node, clock):
    node.callbacks_by_topic["/joy"](DRIVING)
    clock.return_value = LATER_S
    run_timer(node)
    run_timer(node)
    node.publishers_by_topic["/joy"].publish.assert_called_once_with(RELEASED)


def test_nothing_is_published_while_joy_keeps_arriving(node, clock):
    node.callbacks_by_topic["/joy"](DRIVING)
    clock.return_value = LATER_S / 2
    node.callbacks_by_topic["/joy"](DRIVING)
    clock.return_value = LATER_S
    run_timer(node)
    node.publishers_by_topic["/joy"].publish.assert_not_called()


def test_nothing_is_published_after_a_normal_release(node, clock):
    node.callbacks_by_topic["/joy"](DRIVING)
    node.callbacks_by_topic["/joy"](RELEASED)
    clock.return_value = LATER_S
    run_timer(node)
    node.publishers_by_topic["/joy"].publish.assert_not_called()


@pytest.mark.parametrize("stop", [ExternalShutdownException, KeyboardInterrupt])
def test_main_exits_cleanly_on_stop(monkeypatch, stop):
    node = Mock()
    monkeypatch.setattr(joy_watchdog_node, "JoyWatchdogNode", Mock(return_value=node))
    monkeypatch.setattr(joy_watchdog_node.rclpy, "spin", Mock(side_effect=stop))
    try_shutdown = Mock()
    monkeypatch.setattr(joy_watchdog_node.rclpy, "try_shutdown", try_shutdown)

    joy_watchdog_node.main()

    node.destroy_node.assert_called_once()
    try_shutdown.assert_called_once()
