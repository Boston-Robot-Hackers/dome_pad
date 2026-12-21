# I03 The pad sends brief releases while an arrow is held, and the robot jerks

**Priority**: not set

**Date Created:** 2026-12-21

## Symptom

Driving with the pad, the robot stops for about half a second and starts
again, many times a minute. The user felt it with the full stack running
(slam, Nav2, camera, `dome_semantic` discovery) and not with only the base;
the recordings show it equally in both.

Each jerk starts at the pad: in the middle of a held arrow, `/joy` carries
one release (dead-man button 0 off, axes zero). `teleop_twist_joy` then
sends a zero command, the wheels stop, and they start again when the arrow
comes back. Example (full stack, 2026-12-21, 29.26 s into the recording):
turning at 0.30 rad/s; one release, 102 ms after the previous message; the
pad silent 560 ms; the wheels at 0 for about 0.5 s; turning again.

## Tests done

Recorded on the robot on 2026-12-21, 90 s each, driving by pad, with the
Pi on 5 GHz (the pinned access point, −60 dBm, 195 Mbit/s up): the arrival
time of every `/joy`, `/cmd_vel_pad` and `/cmd_vel` message, and in the
third also the pad's axes and buttons and the ESP32's `/odom/unfiltered`.
The data and a write-up are in `dome_semantic`'s
`process/07-runs/stutter1221/`.

| | Base only | Full stack |
|---|---|---|
| Median gap between commands, while driving | 107 ms | 107 ms |
| 99th percentile | 138 ms | 141 ms |
| Longest | 439 ms | 189 ms |
| Lone zero commands in the middle of motion | 23 | 22 |

- `/joy` to `/cmd_vel` adds no delay; the robot's load does not matter.
- The ESP32 is not involved: its odometry came every 21 ms (never over
  32 ms) and the wheels followed each command.
- `joy_watchdog` is not the sender: it releases after 0.5 s of silence,
  and these releases come about 100 ms after the previous message.

Releases followed within 1.5 s by a press (third recording, 90 s):

| Off for | Same arrow again | Count | Likely cause |
|---|---|---|---|
| 7–67 ms | yes | 6 | the switch opening for an instant, or the finger rolling on it |
| 150–650 ms | yes | 5 | the finger slipping off and pressing again |
| 315–1140 ms | no | 13 | changing arrows: normal driving |

The user kept their hand clear of the stop button in the second half;
there were as many releases as in the first.

## Latest theory

The pad reports an arrow released when the contact opens for an instant
(the short ones), or when the finger slips (the longer ones). Nothing on
the robot is at fault.

Two places to fix it, not chosen:

- **Firmware:** report a release only after the arrow has stayed up for
  about 100 ms. Every stop would then come up to 100 ms later.
- **Robot:** `joy_watchdog`, or a node in front of `teleop_twist_joy`,
  holds a release back about 100 ms and drops it if the same arrow comes
  back. The same 100 ms added to every stop, plus a node in the path.

Either way the short ones (6 of 11) go; the slips do not, unless the hold
is made longer.
