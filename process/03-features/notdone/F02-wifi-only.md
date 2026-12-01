# F02 — Everything works over Wi-Fi; Bluetooth is disabled

**Priority**: High

**Date Created:** 2026-12-01

**Done:** no

**Tasks File Created:** yes

**Tests Written:** yes (joy_watchdog; the firmware is manual, see TF02.8)

**Test Passing:** yes for the unit tests; the demo on the robot is not run yet

**Description**: The pad stops using Bluetooth. Driving and the Joke,
Status and C keys go over Wi-Fi, the same way the ROS tab already does:
through rosbridge.

**Why**: requested by the user (2026-12-01). The Bluetooth link drops at
5-10 m (I01), and one radio link is simpler than two sharing the ESP32's
single 2.4 GHz radio.

## What changes

- **The pad publishes `/joy` itself.** It sends `sensor_msgs/Joy` through
  rosbridge, with the same axes and buttons `joy_node` produced, so
  `teleop_twist_joy`, `config/pad.yaml` and `pad_buttons` are unchanged.
- **rosbridge moves from the VM to the Pi.** Driving still never depends on
  the remote computer. `ROSBRIDGE_HOST` in `secrets.h` becomes the Pi's
  address.
- **Wi-Fi is on in every tab**, not only the ROS tab. The ROS tab still
  subscribes to its topics only while it is open.
- **A lost link stops the robot.** The pad repeats `/joy` while an arrow is
  held; a new `joy_watchdog` node on the Pi publishes a released `/joy` when
  the messages stop with the dead-man button held.

## What stays, disabled

- **Firmware:** the BLE gamepad code stays in `main.cpp` behind a build flag
  (`USE_BLE`), off in the default PlatformIO env `cyd` and on in `cyd_ble`.
  With it off, Bluetooth never starts.
- **Robot launch:** `joy_node` stays in `robot.launch.py` behind a launch
  argument, off by default.
- **I01** moves to `deferred/`: it applies only when Bluetooth is turned
  back on.

## Not in this feature

- Changes to dome2. Its `pad` subsystem is assumed to include this package's
  two launch files (unverified; TF02.6 checks it).
- A real topic set for the ROS tab, the battery row, a use for key C.

## How to Demo

**Setup**:
- `ROSBRIDGE_HOST` in `firmware/src/secrets.h` set to the Pi's address;
  firmware flashed from the Mac.
- Pi: `bl dome2 robot.launch.py --options "d c vo p"`.
- VM: `bl dome2 remote.launch.py --options "vo p"`.
- Bluetooth off on the Pi (`bluetoothctl power off`), to prove nothing
  uses it.

**Steps**:
1. Power the pad on. Watch the status bar.
2. On the Drive tab, hold each arrow in turn.
3. Press Joke, then Status.
4. Open the ROS tab.
5. Hold the Up arrow and, while the robot moves, switch the pad off.

**Expected output**:
1. The WiFi dot goes amber, then teal, without opening the ROS tab. There
   is no BT indicator.
2. The robot drives while an arrow is held and stops when it is released.
3. The robot tells a joke, then reports its status.
4. `/odom` and `/scan` show their rates, and driving still works after
   going back to the Drive tab.
5. The robot stops within about half a second.

## Process Gate

After creating this feature file and the corresponding task file, **stop and present the plan to the user**. Do not write any code or content until the user gives explicit approval to proceed.
