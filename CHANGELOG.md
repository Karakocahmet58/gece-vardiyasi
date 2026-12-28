# Changelog

## [0.2.0] - 2026-12-28

### Fixed

- A limit message with a reset time in the past no longer restarts the agent again and again.
- The night no longer stops when one agent changes its task while another one saves the state (Python 3.12 and earlier), or when another program holds the report open.
- Protected paths with brackets, such as `app/[slug]/page.tsx`, are protected as written.
- A check that the end of the night cuts short is finished when the night continues, without running the agent again.
- Checks no longer run old Python bytecode when a file changes within the same second.
- After a forced stop, the night can't continue while an agent from it is still running (macOS and Linux).
- Closing the terminal saves the state, like Ctrl-C.

### Changed

- `repo` has to be the root folder of a repository, and `fikir` needs a place to look. Both used to go wrong later or say nothing.
- The check run shows how long the night will be and warns when it is under an hour.

## [0.1.1] - 2026-12-28

### Fixed

- Test commands that make commits no longer fail in the sandbox when commit signing is turned on.
- `tools/check_text.py` no longer takes "indirim" (discount) for a download step.

## [0.1.0] - 2026-12-28

First public version.
