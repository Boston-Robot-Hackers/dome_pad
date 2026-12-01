# History

## 2026-12-01 (evening) — F02 on the robot: drives, keys and ROS tab work

- **Flashed and run on the Pi and VM.** Driving at the right speed, Joke,
  Status and the ROS tab rates all work over Wi-Fi.
- **Stutter fixed:** `/joy` stalled 1.3-2.1 s at a time until the ESP32's
  Wi-Fi modem sleep was turned off (`ros_link.cpp`). Link changes are now
  logged on serial.
- **ROS tab** needed the Pi's whole workspace pulled and rebuilt
  (`/rosapi/topics` was missing before that).
- **Still open in the demo:** the pad-off stop test and a longer drive.

## 2026-12-01 — F02 coded: the pad is Wi-Fi only

- **Firmware:** the pad publishes `/joy` through rosbridge, repeating it
  every 100 ms while held. Wi-Fi and the WebSocket moved from `ros_tab.cpp`
  to a new `ros_link.cpp` and stay on in every tab. Bluetooth is kept under
  `USE_BLE`, built only by the `cyd_ble` env.
- **Robot side:** rosbridge moved from the VM to the Pi
  (`robot.launch.py`). New `joy_watchdog` node releases `/joy` after 0.5 s
  of silence with a button held. `joy_node` only with `--bluetooth true`.
- **Docs:** spec amended; notes, README and CLAUDE.md updated; I01 deferred.
- **Not done:** the demo on the robot (TF02.8), so F02 is still open.
