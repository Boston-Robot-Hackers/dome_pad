#!/usr/bin/env python3
# test_joy_watchdog — when a silent /joy is due a release
# Author: Pito Salas and Claude Code
# Version: 1
# Created: 2026-12-01
# Updated: 2026-12-01
# Open Source Under MIT license
import pytest

from dome_pad.joy_watchdog import JoyWatchdog

TIMEOUT_S = 0.5
RELEASED = [0, 0, 0, 0]
DRIVING = [1, 0, 0, 0]
KEY_DOWN = [0, 0, 1, 0]


@pytest.fixture
def watchdog():
    return JoyWatchdog(TIMEOUT_S)


def test_no_release_before_any_message(watchdog):
    assert not watchdog.is_release_due(100.0)


def test_release_is_due_after_the_timeout_with_the_dead_man_held(watchdog):
    watchdog.note_joy(DRIVING, 1.0)
    assert not watchdog.is_release_due(1.0 + TIMEOUT_S - 0.01)
    assert watchdog.is_release_due(1.0 + TIMEOUT_S)


def test_a_held_key_also_gets_a_release(watchdog):
    watchdog.note_joy(KEY_DOWN, 1.0)
    assert watchdog.is_release_due(1.0 + TIMEOUT_S)


def test_no_release_while_messages_keep_arriving(watchdog):
    for step in range(20):
        now_s = step * 0.1
        watchdog.note_joy(DRIVING, now_s)
        assert not watchdog.is_release_due(now_s + 0.09)


def test_no_release_when_the_last_message_was_released(watchdog):
    watchdog.note_joy(DRIVING, 1.0)
    watchdog.note_joy(RELEASED, 1.1)
    assert not watchdog.is_release_due(10.0)


def test_only_one_release_per_silence(watchdog):
    watchdog.note_joy(DRIVING, 1.0)
    assert watchdog.is_release_due(2.0)
    assert not watchdog.is_release_due(3.0)


def test_a_new_press_after_a_release_is_watched_again(watchdog):
    watchdog.note_joy(DRIVING, 1.0)
    assert watchdog.is_release_due(2.0)
    watchdog.note_joy(DRIVING, 5.0)
    assert watchdog.is_release_due(5.0 + TIMEOUT_S)


@pytest.mark.parametrize("timeout_s", [0.0, -1.0])
def test_a_timeout_that_is_not_positive_is_rejected(timeout_s):
    with pytest.raises(ValueError):
        JoyWatchdog(timeout_s)
