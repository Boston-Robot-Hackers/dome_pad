# Current Status — dome_pad

## Open

### Pick up here (2026-12-01, evening): F02 drives; finish its demo

**The pad drives the robot over Wi-Fi**, at the right speed, flashed and
running on the Pi. A stutter (1-2 s stalls in `/joy`) was fixed by turning
the ESP32's Wi-Fi modem sleep off. Results are in TF02.8.

- **Left in F02's demo** (`process/03-features/notdone/F02-wifi-only.md`):
  - Joke and Status keys. Joke needs the VM launch with `vo p`, pulled and
    rebuilt; Status needs dome_control rebuilt cleanly on the Pi (its
    `telemetry_node` crashes on a stale build).
  - ROS tab rates for `/odom` and `/scan` (rosbridge logged one
    `/rosapi/topics does not exist` error; check it recovers).
  - Switching the pad off while an arrow is held: the robot must stop
    within about half a second.
  - A longer drive, at the distance where Bluetooth used to drop.
- Then record the results in TF02.8 and run `/close-feature 02`.
- **If the link drops again:** watch the pad's serial output for `Link:`
  lines (`notes.md`, "The Wi-Fi link"). One 16 s drop on the first firmware
  was never explained.
- **Launch:** Pi `bl dome2 robot.launch.py --options "d c vo p"`, VM
  `bl dome2 remote.launch.py --options "vo p"`.
- **Unverified:** the pad's battery draw with Wi-Fi always on and modem
  sleep off.
- dome2's `remote.launch.py` docstring still says dome_pad starts rosbridge
  on the VM; that is stale (another repo).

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
