# Current Status — dome_pad

## Open

### Pick up here (2026-12-01): F02 is coded, not yet tried on the robot

**F02 makes the pad Wi-Fi only**; Bluetooth is kept but disabled. Everything
except the demo (TF02.8) is done on the Mac. **Nothing is committed and the
pad is not flashed.**

- **Before the demo:**
  - Set `ROSBRIDGE_HOST` in `firmware/src/secrets.h` to the Pi's address,
    then flash from the Mac (`uvx --from platformio pio run -t upload` in
    `firmware/`).
  - On the Pi: check `rosbridge_server` is installed (`ros2 pkg prefix
    rosbridge_server`), pull, `colcon build --packages-select dome_pad`.
    Pull and rebuild on the VM too.
- **Then run F02's demo** (`process/03-features/notdone/F02-wifi-only.md`),
  including switching the pad off while driving, and record the result in
  TF02.8. Close F02 with `/close-feature 02` if it passes.
- **How it works now:** the pad publishes `/joy` through rosbridge on the Pi
  and repeats it every 100 ms while held; `joy_watchdog` on the Pi releases
  `/joy` after 0.5 s of silence. Details in `notes.md`, "The Wi-Fi link".
- **Launch (unchanged commands):** Pi `bl dome2 robot.launch.py --options
  "d c vo p"`, VM `bl dome2 remote.launch.py --options "vo p"`.
- **Unverified:** whether 500 ms is long enough for the pad's TCP connect to
  the Pi (TF02.3); the pad's battery draw with Wi-Fi always on.
- dome2's `remote.launch.py` docstring still says dome_pad starts rosbridge
  on the VM; that is stale (another repo).
- The speech delay after a key press is dome_voice's F15, not dome_pad.

### Firmware is built on the Mac only

- **Don't build or flash the firmware on the Pi** (the user's decision,
  2026-11-22). On the Pi, dome_pad is only the ROS package; leave
  `firmware/` alone.
- `firmware/src/secrets.h` (git-ignored: Wi-Fi password, `ROSBRIDGE_HOST`)
  exists only on the Mac, so the Pi's checkout couldn't build it anyway.
  Firmware changes are made and flashed from the Mac
  (`uvx --from platformio pio run -t upload` in `firmware/`).

### Open issues

- None open. **I01 (Bluetooth drops) is deferred**: it applies only to the
  BLE build.

### Ideas, not started

- A real set of topics for the ROS tab, in place of `/odom` and `/scan`.
- The battery on the ROS tab: dome_telemetry publishes
  `dome_telemetry_msgs/BatteryStats` on `/telemetry/battery`.
- A use for key C.
