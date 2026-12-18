# I02 The pad's commands arrive late, and the robot jerks

**Priority**: not set

**Date Created:** 2026-12-18

## Symptom

During `dome_semantic`'s recording `disc3` (2026-12-18), driven with the pad
under `dm slam`, the user felt the robot jerk "many times".

The pad reaches the robot over Wi-Fi: `/joy` is published by
`rosbridge_websocket`, and `teleop_twist_joy_node` turns it into
`/cmd_vel_pad`, which goes into `twist_mux`.

`/cmd_vel_pad` was logged from 17:31:18 to 17:34:44, with the time of each
message. While a direction was held:

| | Value |
|---|---|
| Intervals between messages | 1,358 |
| Median interval | 0.106 s (about 10 a second) |
| Longer than 0.15 s | 90 |
| Longer than 0.3 s | 30 |
| 0.5 s or longer | 20 |
| Longest | 0.55 s |

**`twist_mux` drops the pad after 0.5 s of silence** (`dome2`'s
`config/twist_mux.yaml`, `pad: timeout: 0.5`). Each gap of 0.5 s or more
stops the robot's commands until the next message arrives, which is a stop
and a start. Twenty of those in three and a half minutes fits what the
user felt.

The log: `~/.dome/bags/cmdwatch-20261218-1729.log`, one line per message
on every `cmd_vel` topic (time, topic, linear x, angular z).

## Tests done

- Only the logging above. The gaps start at 17:31:25 and run to the end of
  the log.

## Latest theory

The gaps come from one of two places, and the log cannot tell which:

- **Wi-Fi:** the pad's messages are delayed or bunched on the way.
- **The robot's load:** the load average was 5.9 on 4 cores, with Nav2, the
  camera, the depth cloud and a bag recorder running. A starved
  `rosbridge_websocket` or `teleop_twist_joy_node` would delay messages the
  same way.

Not checked: whether the motor driver (`gendrv`) has its own, shorter
timeout, which would make the shorter gaps jerk too.

**Wi-Fi is the stronger suspect.** The robot pings its router once a
second (`dome2/tools/wifi_log.sh`, `~/wifi-log/2026-12-18.log`):

| | 17:31 to 17:35, the jerky drive | 17:49 to 17:54 |
|---|---|---|
| Pings with no answer | 20 of 249 | 100 of 374 |
| Median reply | 21 ms | 36 ms |
| Slowest 5% | 0.86 s or more | 2.9 s or more |
| Slowest | 4.5 s | 4.4 s |

The signal was strong (−25 to −42 dBm) and power saving was off, but the
link rate was low: mostly 5.5 to 7.2 Mbit/s, on 2.4 GHz channel 11. A
strong signal with a low rate usually means interference or a crowded
channel. *Inferred; the channel was not surveyed.*

Telling the two apart: log `/joy`'s arrival times with the robot idle (no
Nav2, no camera), then with the full `dm slam` load, from the same spot.
