# History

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
