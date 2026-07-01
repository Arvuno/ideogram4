"""Magic-prompt pre-flight check, isolated so it can be tested without torch
or the ideogram4 model code.

Lives at the repo root (next to run_inference.py) so the helper is
importable by both the CLI and the tests.
"""

from __future__ import annotations

import argparse
import os


def _resolve_magic_prompt_key(explicit: str | None) -> str | None:
  """Resolve the magic-prompt API key.

  Precedence:
    1. ``explicit`` (the ``--magic-prompt-key`` value).
    2. ``$MAGIC_PROMPT_API_KEY``.
    3. ``$IDEOGRAM_API_KEY``.
  Returns the first non-empty match, or None if all are missing.
  """
  if explicit:
    return explicit
  env_key = os.environ.get("MAGIC_PROMPT_API_KEY")
  if env_key:
    return env_key
  return os.environ.get("IDEOGRAM_API_KEY") or None


def check_magic_prompt_key(args: argparse.Namespace) -> str | None:
  """Resolve and return the magic-prompt API key, or None if not available.

  Returns:
    - ``None`` if ``--magic-prompt`` is disabled (caller should skip the
      pre-flight entirely).
    - A non-empty string with the resolved key (``--magic-prompt-key``,
      ``$MAGIC_PROMPT_API_KEY``, or ``$IDEOGRAM_API_KEY``) when pre-flight
      passes.
    - ``None`` if pre-flight fails (caller is expected to call
      ``parser.error(...)`` with a user-facing message).

  As a convenience for callers that re-use ``args.magic_prompt_key`` after
  the pre-flight, the resolved key is also written back onto ``args``.
  """
  if not getattr(args, "magic_prompt", False):
    return None
  resolved = _resolve_magic_prompt_key(getattr(args, "magic_prompt_key", None))
  if resolved is not None:
    # Populate args so downstream code can rely on args.magic_prompt_key
    # being set whenever the pre-flight passes.
    args.magic_prompt_key = resolved
  return resolved
