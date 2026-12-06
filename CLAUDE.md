# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

Read and follow all rules in the `.claude/` folder:
- @.claude/process.md — development workflow, feature/task tracking rules, and
  agent model selection
- `process/02-doc/current.md` — session handoff; only the `## Open` section
  matters for new work, see `process/02-doc/history.md` for the completed-work
  log
- `process/02-doc/notes.md` — semi-permanent project notes

Before writing or reviewing code, read and follow `.claude/style_guide.md`
(coding standards, style rules, and review checklist) — apply it yourself
before committing; do not substitute a generic/plugin review for it.

We are developing dome_pad, the Yellow Pad touchscreen gamepad for the DOME robot:
its ESP32 firmware (`firmware/`, PlatformIO) and a ROS 2 package (rosbridge +
teleop + `joy_watchdog` on the robot, `pad_buttons` on the remote computer).
The pad works over Wi-Fi only; its Bluetooth code is kept but disabled (F02).
All process files live under `process/`: literate docs in `process/01-literate/`, project docs in
`process/02-doc/`, features in `process/03-features/`, tasks in
`process/04-tasks/`, issues in `process/05-issues/`, and the spec at
`process/02-doc/spec.md`.

## Larger project

This repo is part of the DOME larger project; **dome2 is the lead repo**.
The rank file is the only ranking of open work across the DOME packages.
Only the user changes it: propose a change and wait.

- **Rank file:** `~/ros2_ws/src/dome2/stack/backlog-rank.md`
- **Backlog command:** `make -C ~/ros2_ws/src/dome2 backlog`

## Commands

There is no `uv` on the Pi or the VM. Tests: `/usr/bin/python3 -m pytest test/`
there, or `PYTHONPATH=. uvx pytest test/` on the Mac (conftest fakes rclpy).
Ruff: `uvx ruff format` / `uvx ruff check` on changed files only. Firmware:
`cd firmware && uvx --from platformio pio run` (add `-t upload` to flash).

## Session Start

At session start, read `process/02-doc/current.md`'s `## Open` section for status and
next steps. If it is unreadable, fall back to `git log --oneline -15` and say
so. (The `/start` skill already does this in more depth — use it when
available; this is the fallback.)

## Workflow & Approval Gates

Do not run tests, commits, or multi-file changes until the user has explicitly
approved the plan. Present the plan, wait for "go", then execute. Never jump ahead
of a process gate.

- **Stuck-loop rule**: if the same tool call fails or returns unchanged output
  twice, stop retrying. Report the failure, what was tried, and a proposed
  workaround (e.g. `cat` via Bash instead of Read), then wait for direction.

## Accuracy Rules

Never state a fact about the environment (model backend, Docker availability,
schema semantics, file existence) from naming conventions or inference. Read the
config/file first, then state the finding and cite the source. If you cannot
verify, say "unverified" explicitly.

## Environment & Data Access

This checkout may not include required credentials or data files. Before any
live external-system or data-extract work, check for these and stop with a
short list of what's missing instead of improvising.

## Hazards before any edit

- `firmware/src/secrets.h` holds Wi-Fi credentials; it is git-ignored. Never print or commit it.
- `LINEAR_MAX` / `ANGULAR_MAX` in `firmware/src/main.cpp` must match `scale_linear.x` / `scale_angular.yaw` in `config/pad.yaml`.

## Write Safety

Treat any live external system (database, API, SaaS platform) as read-only by
default. Do not write, update, or delete data through a live integration
unless the user has explicitly approved it. If the project has a dedicated
read-only client/wrapper, use it exclusively — do not construct or reach
through to the raw client elsewhere. If a task seems to need a write, stop
and ask; it is rarely the right default.

## Tone

No flattery, no praise openers ("Great question!", "You're absolutely right").
Lead with the answer or the finding. Be direct and terse.
