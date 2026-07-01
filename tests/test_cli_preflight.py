"""Tests for the magic-prompt pre-flight check (no torch, no ideogram4)."""

from __future__ import annotations

import argparse

import pytest

from cli_preflight import check_magic_prompt_key, _resolve_magic_prompt_key


def test_check_returns_true_when_magic_prompt_disabled() -> None:
  args = argparse.Namespace(magic_prompt=False, magic_prompt_key=None)
  assert check_magic_prompt_key(args) is None


def test_check_returns_true_when_flag_key_set() -> None:
  args = argparse.Namespace(magic_prompt=True, magic_prompt_key="sk-abc")
  # Pre-flight passes AND the resolved key is written back onto args.
  assert check_magic_prompt_key(args) == "sk-abc"
  assert args.magic_prompt_key == "sk-abc"


def test_check_returns_false_when_no_key_anywhere() -> None:
  args = argparse.Namespace(magic_prompt=True, magic_prompt_key=None)
  with pytest.MonkeyPatch.context() as mp:
    mp.delenv("MAGIC_PROMPT_API_KEY", raising=False)
    mp.delenv("IDEOGRAM_API_KEY", raising=False)
    assert check_magic_prompt_key(args) is None


def test_check_resolves_via_magic_prompt_api_key_env(monkeypatch) -> None:
  """When no flag key is set but $MAGIC_PROMPT_API_KEY is, pre-flight
  passes and args.magic_prompt_key is populated from the env."""
  monkeypatch.delenv("IDEOGRAM_API_KEY", raising=False)
  monkeypatch.setenv("MAGIC_PROMPT_API_KEY", "sk-from-env")
  args = argparse.Namespace(magic_prompt=True, magic_prompt_key=None)
  assert check_magic_prompt_key(args) == "sk-from-env"
  assert args.magic_prompt_key == "sk-from-env"


def test_check_resolves_via_ideogram_api_key_env(monkeypatch) -> None:
  """When no flag key and no $MAGIC_PROMPT_API_KEY, but $IDEOGRAM_API_KEY
  is set, pre-flight passes and args.magic_prompt_key is populated from
  the env."""
  monkeypatch.delenv("MAGIC_PROMPT_API_KEY", raising=False)
  monkeypatch.setenv("IDEOGRAM_API_KEY", "sk-ideo")
  args = argparse.Namespace(magic_prompt=True, magic_prompt_key=None)
  assert check_magic_prompt_key(args) == "sk-ideo"
  assert args.magic_prompt_key == "sk-ideo"


def test_resolve_prefers_explicit_then_magic_then_ideogram(monkeypatch) -> None:
  monkeypatch.delenv("MAGIC_PROMPT_API_KEY", raising=False)
  monkeypatch.delenv("IDEOGRAM_API_KEY", raising=False)
  assert _resolve_magic_prompt_key("sk-explicit") == "sk-explicit"
  monkeypatch.setenv("MAGIC_PROMPT_API_KEY", "sk-magic")
  assert _resolve_magic_prompt_key(None) == "sk-magic"
  monkeypatch.setenv("IDEOGRAM_API_KEY", "sk-ideo")
  monkeypatch.delenv("MAGIC_PROMPT_API_KEY")
  # An explicit=None (not just "") falls through to env lookup.
  assert _resolve_magic_prompt_key(None) == "sk-ideo"
  # But an empty env var is treated as missing.
  monkeypatch.setenv("MAGIC_PROMPT_API_KEY", "")
  monkeypatch.delenv("IDEOGRAM_API_KEY")
  assert _resolve_magic_prompt_key(None) is None
