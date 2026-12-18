#!/usr/bin/env python3
# Copyright (c) 2026 Adam McKenna
# Released under GPL-3.0-or-later as described in the file LICENSE.
# Author: Adam McKenna <adam@mysticflounder.ai>
#
# sync-lake-build.py — install and advertise the active plugin's lake-build wrapper.
#
# Usage:
#   Configured as a SessionStart hook; reads hook event JSON from stdin.
"""lean-usage SessionStart — deploy the plugin-shipped global build wrapper to a
stable path and advertise a PATH-independent command for it.

Hosts install plugins into versioned cache directories and delete the old one
on update. A session that was told to run the wrapper from a cache directory
would lose it on the next plugin update. So the hook copies the wrapper to
``~/.local/share/lean-usage/bin/lake-build``, a path that does not change
between versions, points ``~/.local/bin/lake-build`` at that copy, and
advertises the copy. The copy is rewritten only when the plugin's wrapper bytes
differ, so each SessionStart brings it up to date.

Best-effort: exits 0 on success or failure — a missing copy or symlink is never
a reason to block session start. If the copy cannot be written, the context
falls back to the plugin's own wrapper path.
"""
import json
import os
import shlex
import sys
from pathlib import Path


STABLE_RELATIVE = Path(".local") / "share" / "lean-usage" / "bin" / "lake-build"
LINK_RELATIVE = Path(".local") / "bin" / "lake-build"


def wrapper_path() -> Path:
    # Resolve the plugin root from the running script. hooks/ and bin/ are
    # siblings in both a source checkout and an installed host cache.
    return Path(__file__).resolve().parent.parent / "bin" / "lake-build"


def stable_path() -> Path:
    return Path.home() / STABLE_RELATIVE


def install_stable_copy() -> bool:
    """Best-effort copy of the plugin wrapper to the stable path."""
    src = wrapper_path()
    target = stable_path()
    try:
        data = src.read_bytes()
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_file() and not target.is_symlink() and target.read_bytes() == data:
            if not os.access(target, os.X_OK):
                target.chmod(0o755)
            return True
        tmp = target.parent / f".lake-build.{os.getpid()}"
        tmp.write_bytes(data)
        tmp.chmod(0o755)
        os.replace(tmp, target)  # atomic on POSIX
        return True
    except OSError:
        return False


def advertised_wrapper() -> Path:
    """Prefer the stable copy; fall back to the plugin's own wrapper."""
    stable = stable_path()
    if stable.is_file():
        return stable.resolve()
    return wrapper_path()


def direct_wrapper_command(wrapper: Path) -> str:
    """Return a shell-safe command that does not depend on PATH shims."""
    interpreter = Path(sys.executable).resolve()
    return " ".join(shlex.quote(str(path)) for path in (interpreter, wrapper))


def install_symlink(src: Path) -> bool:
    """Best-effort install; return whether the desired symlink is present."""
    if not src.is_file():
        return False
    target = Path.home() / LINK_RELATIVE
    target_dir = target.parent
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        # A regular file is unexpected and may contain local work. Preserve it;
        # the PreToolUse guard should prevent agents from creating one here.
        if os.path.lexists(target) and not target.is_symlink():
            return False
        if target.is_symlink():
            try:
                if target.resolve(strict=False) == src.resolve():
                    return True
            except (OSError, RuntimeError):
                pass
        tmp = target_dir / f".lake-build.{os.getpid()}"
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass
        os.symlink(src, tmp)
        os.replace(tmp, target)  # atomic on POSIX
        return True
    except OSError:
        return False


def emit_session_context(wrapper: Path) -> None:
    command = direct_wrapper_command(wrapper)
    output = {
        "systemMessage": (
            "lean-usage: EXPERIMENTAL AI SOFTWARE — use at your own risk. "
            "Hooks can execute commands and change local files. No warranty; "
            "liability limitations apply where permitted by law. "
            "Read the plugin's DISCLAIMER.md; keep backups and verify results."
        ),
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": (
                "When project policy authorizes a Lean/Lake build, use this "
                "absolute-path wrapper invocation (append target arguments as needed):\n"
                f"```sh\n{command}\n```"
            ),
        }
    }
    sys.stdout.write(json.dumps(output) + "\n")
    sys.stdout.flush()


def main() -> None:
    # Drain stdin so the hook host doesn't see a broken pipe; check invocationNum on Antigravity.
    install = True
    try:
        raw = sys.stdin.read()
        if raw.strip():
            data = json.loads(raw)
            if data.get("invocationNum", 1) > 1:
                install = False
    except Exception:
        pass
    if install:
        if install_stable_copy():
            install_symlink(stable_path())
        else:
            install_symlink(wrapper_path())
    # Context is useful even when installation is unavailable or is skipped on
    # a repeated SessionStart invocation.
    emit_session_context(advertised_wrapper())


if __name__ == "__main__":
    main()
