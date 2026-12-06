# dome_pad — Spec

dome_pad is the Yellow Pad, a handheld touchscreen gamepad for the DOME
robot: an ESP32-2432S028R ("Cheap Yellow Display") running this repo's
firmware, plus the ROS 2 package that connects it to the robot.

## Scope

- **Firmware** (`firmware/`): a Wi-Fi gamepad with Drive, ROS and Settings
  tabs. It publishes `sensor_msgs/Joy` on `/joy` through rosbridge on the
  robot. Drive sends stick values with button 0 held as the dead-man button;
  the Joke, Status and C keys are buttons 1-3. The ROS tab shows the publish
  rates of a few fixed topics (now `/odom` and `/scan`) over the same
  rosbridge connection; nothing else is subscribed. Power saving: dimming,
  deep sleep, runtime tracking.
- **Bluetooth is disabled, not removed** (F02). The BLE gamepad code stays
  in the firmware behind a build flag, and `joy_node` stays in
  `robot.launch.py` behind a launch argument; both are off by default.
- **Robot side** (`launch/robot.launch.py`, dome2's `pad` subsystem):
  rosbridge, `teleop_twist_joy`, and `joy_watchdog`. `/cmd_vel_pad` is published
  only while the dead-man button is held. **Driving never depends on the
  remote computer.**
- **Dead-man over Wi-Fi:** the pad repeats `/joy` while an arrow is held. If
  `/joy` goes quiet with the dead-man button held, `joy_watchdog` publishes a
  released `/joy`, so a lost link stops the robot.
- **Remote side** (`launch/remote.launch.py`, dome2's remote `pad`
  subsystem): `pad_buttons`, which acts once per press of a mapped button: a
  question on `/voice/llm_text` for dome_voice's `llm_node` (conversational
  keys), or an intent on `/intent` for dome_control (command keys, which
  skip the LLM).

## Button map

| `/joy` button | Pad | Action |
|---|---|---|
| 0 | any arrow | dead-man button; never mapped |
| 1 | Joke | "Tell me a robot joke." to the LLM |
| 2 | Status | `get_status` intent straight to `/intent` (no LLM); dome_control answers it |
| 3 | C | unassigned |

## Out of scope

- Talking DDS directly from the pad; it uses rosbridge.
- LLM and speech code; dome_voice owns them.

## Key ROS interfaces

| Topic | Type | Direction |
|---|---|---|
| `/joy` | `sensor_msgs/Joy` | pad (via rosbridge), joy_watchdog → teleop, pad_buttons |
| `/cmd_vel_pad` | `geometry_msgs/Twist` | teleop → dome2's `twist_mux` (F14) |
| `/voice/llm_text` | `std_msgs/String` | pad_buttons → llm_node |
| `/intent` | `std_msgs/String` (intent JSON) | pad_buttons → dome_control |
