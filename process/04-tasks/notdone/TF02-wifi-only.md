# TF02 Everything works over Wi-Fi; Bluetooth is disabled, for Feature F02

**Date Created:** 2026-12-01

Firmware steps (TF02.0-TF02.3) are built and flashed on the Mac. The Python
steps (TF02.4-TF02.5) are unit-tested on the Mac; the demo needs the Pi.

## TF02.0 — Split the rosbridge connection out of the ROS tab

**Status**: done (2026-12-01); manual test pending in TF02.8

**Description**: Move Wi-Fi joining and the rosbridge WebSocket from
`firmware/src/ros_tab.cpp` into a new `ros_link.cpp` / `ros_link.h`.

- The link starts in `setup()` and runs every loop, in every tab.
  `selectTab` no longer turns Wi-Fi on and off.
- It stops only before deep sleep (close frame, then Wi-Fi off, as
  `rosTabStop` does now).
- `ros_tab.cpp` keeps the page: it subscribes when the tab opens and
  unsubscribes when it closes, so no topic data arrives while driving.
- `RosLink` and the status bar's WiFi indicator read the link, not the tab.
  The `OFF` state goes (Wi-Fi is never off while awake).

**Test**: `pio run` builds with no warnings. Manual: the WiFi dot goes teal
on the Drive tab; the ROS tab shows rates as before.

**Result (2026-12-01)**: done as described, with one difference: `RosLink`
keeps its `OFF` state, because the BLE build still turns Wi-Fi off outside
the ROS tab. Builds with no warnings. Manual test not run (needs the pad).

## TF02.1 — The pad publishes `/joy` through rosbridge

**Status**: done (2026-12-01); manual test pending in TF02.8

**Description**: A Wi-Fi version of `sendGamepad()` in `main.cpp`.

- Advertise `/joy` as `sensor_msgs/Joy` on each (re)connect.
- `axes[0]` is turn (+1 left), `axes[1]` is forward (+1 up), as floats in
  -1..1 from the same speed settings; `buttons[0..3]` as now. This matches
  what `joy_node` gave, so `config/pad.yaml` is unchanged.
- Publish on every change, and **every 100 ms while any arrow or key is
  held** (the heartbeat the watchdog needs). Nothing is sent while idle.
- On connect, publish one released message, as the BLE code does.

**Test**: `pio run` builds. Manual, on the Pi: `ros2 topic echo /joy` shows
the right axes and buttons for each arrow and key, about 10 Hz while held,
silent when idle.

**Result (2026-12-01)**: done; `sendGamepad()` and `repeatJoyWhileHeld()`
in `main.cpp`, advertise in `rosLinkOnConnect()`. Builds. Manual test not
run (needs the pad and the Pi).

## TF02.2 — Bluetooth behind a build flag, off

**Status**: done (2026-12-01); manual test pending in TF02.8

**Description**: `USE_BLE` (0 by default, set in `platformio.ini`).

- With it off: no `BleGamepad` include, object or `begin()`, and no BT
  indicator in the status bar.
- With it on: the firmware behaves as it does today (BLE for `/joy`), and
  the Wi-Fi `/joy` publisher is off, so the two never both publish.
- The BLE code is kept in place under `#if USE_BLE`, not deleted. The
  library stays in `lib_deps`.
- Update the comments that say Bluetooth is required (CPU speed, deep
  sleep).

**Test**: `pio run` builds with `USE_BLE=0` and with `USE_BLE=1`, no
warnings. Manual: with the default build, the Pi's `bluetoothctl devices`
scan does not see "Yellow Pad".

**Result (2026-12-01)**: done as a second PlatformIO env, not a flag to
edit: `cyd` sets `USE_BLE=0` (the default env), `cyd_ble` sets `USE_BLE=1`.
Both build with no warnings (`cyd`: RAM 14.6%, flash 32.3%; `cyd_ble`:
17.8%, 41.3%). The Bluetooth scan check is not run.

## TF02.3 — Touch stays responsive while rosbridge is unreachable

**Status**: done (2026-12-01); manual test pending in TF02.8

**Description**: Today each reconnect attempt can freeze touch for up to
1.5 s (`WEBSOCKETS_TCP_TIMEOUT`), which only mattered on the ROS tab. Now
it affects every tab. Reduce it (shorter timeout, longer retry interval, or
both) and record the numbers chosen in `notes.md`.

**Test**: manual. With rosbridge stopped, tabs and Settings respond without
a noticeable stall. Not automatable: it needs the touchscreen.

**Result (2026-12-01)**: `WEBSOCKETS_TCP_TIMEOUT` 1500 → 500 ms, retry
interval 3 → 5 s (`RECONNECT_MS` in `ros_link.cpp`): at worst 0.5 s frozen
in every 5 s, down from 1.5 s in every 3 s. Recorded in `notes.md`. Manual
test not run; if 500 ms proves too short for the Pi to accept a connection,
the WiFi dot will stay amber.

## TF02.4 — `joy_watchdog` node

**Status**: done (2026-12-01)

**Description**: A new node on the Pi, split like `pad_buttons`: pure logic
in `dome_pad/joy_watchdog.py`, the ROS wrapper in
`dome_pad/joy_watchdog_node.py`, an entry point in `setup.py`.

- It subscribes to `/joy`. If the last message had button 0 held and
  nothing arrives for **0.5 s** (a parameter), it publishes one `/joy` with
  all axes zero and all buttons released.
- It ignores its own messages and stays quiet while the pad is idle.
- Whether the base already times out `/cmd_vel` is unverified; this node
  makes the stop not depend on it.

**Test**: unit tests on the logic (TF02.7).

**Result (2026-12-01)**: done. It releases when **any** button was held,
not only button 0, so a key held when the link drops is released too. It
doesn't need to ignore its own messages: its released message just leaves
it idle.

## TF02.5 — Launch files: rosbridge on the Pi

**Status**: done (2026-12-01); manual test pending in TF02.8

**Description**:

- `launch/robot.launch.py`: starts rosbridge (pings on, as now),
  `teleop_twist_joy` and `joy_watchdog`. `joy_node` stays, behind a
  `bluetooth` argument that defaults to off.
- `launch/remote.launch.py`: starts only `pad_buttons`.
- `secrets.h.sample`: `ROSBRIDGE_HOST` is described as the Pi's address.
  The user edits the real `secrets.h`.
- `package.xml` description updated; dependencies stay.

**Test**: launch files aren't unit-tested in this repo (they need
better_launch and ROS). Manual: `bl dome_pad robot.launch.py` on the Pi
starts the three nodes; `ros2 node list` confirms it.

**Result (2026-12-01)**: done; ruff clean. Manual test not run (needs the
Pi).

## TF02.6 — Docs and I01

**Status**: done (2026-12-01)

**Description**:

- `spec.md` was amended when F02 was created (2026-12-01); check it against
  what was built.
- `notes.md`, the README and CLAUDE.md's project description: Wi-Fi only,
  rosbridge on the Pi, the watchdog, `USE_BLE`.
- Move `process/05-issues/open/I01-ble-connection-drops.md` to `deferred/`
  with a line saying why.
- Check that dome2's `pad` subsystem only includes this package's launch
  files, and that `rosbridge_server` is installed on the Pi. Report either
  one if it needs work outside this repo.

**Test**: none; documentation.

**Result (2026-12-01)**: docs and I01 done. dome2's `pad` subsystem does
only include these two launch files (`LAUNCH_FILES` in dome2's
`launch/robot.launch.py` and `remote.launch.py`), so dome2 needs no code
change; its `remote.launch.py` docstring still says "dome_pad's rosbridge
and button node", which is now stale. **Not checked: whether
`rosbridge_server` is installed on the Pi** (this was done on the Mac).

## TF02.7 — Tests

**Status**: done (2026-12-01)

**Description**: `test/test_joy_watchdog.py` and
`test/test_joy_watchdog_node.py`, in the style of the `pad_buttons` tests.

- A release is published after the timeout when the dead-man button was
  held.
- No release while messages keep arriving.
- No release when the last message was already released, and only one
  release per silence.
- The node wires the subscription, the timer and the publisher to the
  logic.

Run `PYTHONPATH=. uvx pytest test/` and ruff on the changed files.

**Result (2026-12-01)**: done. 33 tests pass on the Mac
(`PYTHONPATH=. uvx pytest test/`), ruff clean. `conftest.py`'s fake node
gained timers, parameters and a clock.

## TF02.8 — Demo on the robot

**Status**: not done

**Description**: Flash from the Mac, then run F02's demo on the Pi and VM,
including the switch-off-while-driving step. Record the result here.

**Test**: this is the test.

**Results so far (2026-12-01)**, on the robot with `d c vo p`:

- **Driving works, at the right speed.** The pad connected to rosbridge on
  the Pi 3 s after the server started.
- **Stutter found and fixed.** Holding Forward, the robot hesitated and
  `joy_watchdog` released several times. `ros2 topic hz /joy -w 50` on the
  Pi showed gaps of 1.3-2.1 s and bursts (min 0.000 s), and once the pad's
  connection dropped and came back 16 s later. Turning the ESP32's Wi-Fi
  modem sleep off (`ros_link.cpp`) removed the stutter; it stayed gone with
  the Pi's Bluetooth powered on again. Only a few minutes were driven, and
  the 16 s drop was not explained separately.
- **Signal at the pad:** -54 to -57 dBm.
- **ROS tab works**, after a fix on the Pi. At first both rows stayed on
  "not published" and rosbridge logged `Service /rosapi/topics does not
  exist`, though `rosapi_node` had started. After the user pulled every
  package on the Pi and rebuilt the workspace, `/odom` and `/scan` show
  their rates. Which package was stale was not identified.
- **Joke and Status work** (VM launch `vo p` up, after the Pi rebuild).
- **Reconnects by itself.** The pad's serial log showed it connected with
  no drop for 7 minutes on the fixed firmware, refused every 5 s while the
  Pi's launch was down for the rebuild, and reconnected when it came back.
- **Not yet run:** switching the pad off while an arrow is held, and a
  longer drive at the distance where Bluetooth used to drop.
- Outside this repo: dome_control's `telemetry_node` crashed on the Pi
  (`undefined symbol ... announcement__convert_to_py`, a stale build).
