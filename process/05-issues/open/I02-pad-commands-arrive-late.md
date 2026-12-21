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

The robot's load (5.9 on 4 cores during the drive) was the other suspect.
It is now the weaker one: from 17:49 to 17:54, with the stack stopped and
the robot standing still, a quarter of the router pings still went
unanswered, on 2.4 GHz.

Not checked: whether the motor driver (`gendrv`) has its own, shorter
timeout, which would make the shorter gaps jerk too.

**Wi-Fi is the cause, and the band is why.** The robot pings its router
once a second (`dome2/tools/wifi_log.sh`, `~/wifi-log/`). Split by the band
the Pi was on:

| Day | On 5 GHz | On 2.4 GHz | Fell to 2.4 GHz at |
|---|---|---|---|
| 2026-12-16 | 2.8% lost or over 0.5 s | 20% | 17:02 |
| 2026-12-17 | 3.4% | 45% | 17:04 |
| 2026-12-18 | 3.5% | 14% | 15:52, back to 5 GHz at 18:03 |

**The whole drive was on 2.4 GHz** (channel 11). During it, 20 of 249
pings went unanswered and replies took up to 4.5 s. The 2.4 GHz signal
was strong (−25 to −42 dBm) but the link ran at 5.5 to 7.2 Mbit/s; on
5 GHz the signal is weaker (−63 to −66 dBm) and the link runs at about
200 to 300 Mbit/s.

This is the same band problem as `dome2` I02 (EKF stalls), which tracks
the fix: keep the Pi on the eero's 5 GHz band. Netplan's `band: 5GHz`
alone does not hold it there; pinning the access point's `bssid` has not
been tried.

**Next:** once the Pi is held on 5 GHz, drive with the pad and log
`/cmd_vel_pad` again. If the gaps are gone, close this as `dome2` I02's.

## Update 2026-12-21: the check above, on 5 GHz

The Pi is now held on the 5 GHz access point (`bssid` pinned; −60 dBm,
195 Mbit/s up). Driving with the pad, the gaps are gone: median 107 ms,
99th percentile 138–141 ms, longest 189–439 ms, with and without the full
stack (`dome_semantic`'s `process/07-runs/stutter1221/`). No gap reached
twist_mux's 0.5 s timeout.

The robot still jerks, for another reason: the pad itself sends brief
releases. That is I03. This issue can be closed as `dome2` I02's, if the
user agrees.
