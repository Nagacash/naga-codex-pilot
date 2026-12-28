import asyncio
import sys

import pytest

from openskydive.providers import Frame, Message, ProviderError, get_provider
from openskydive.providers import punani as pn

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="the fake CLI is a shell script")


def fake_cli(tmp_path, help_text, body):
    exe = tmp_path / "punani"
    exe.write_text(f'#!/bin/sh\nif [ "$1" = --help ]; then echo "{help_text}"; exit 0; fi\n{body}\n')
    exe.chmod(0o755)
    return str(exe)


def run(provider):
    async def go():
        frame = Frame(jpeg=b"\xff\xd8", width=1, height=1, t=0.0)
        return "".join([c async for c in provider.stream([Message("user", "hi")], images=[frame])])

    return asyncio.run(go())


def test_streams_the_reply_and_sends_the_picture(tmp_path, monkeypatch):
    seen = tmp_path / "stdin.json"
    monkeypatch.setattr(pn, "find_punani", lambda: fake_cli(tmp_path, "--complete", f"cat > {seen}; printf done"))
    assert run(get_provider("punani:")) == "done"
    assert "data:image/jpeg;base64," in seen.read_text()


def test_an_old_punani_gets_no_input(tmp_path, monkeypatch):
    ran = tmp_path / "ran"
    monkeypatch.setattr(pn, "find_punani", lambda: fake_cli(tmp_path, "--print", f"touch {ran}"))
    with pytest.raises(ProviderError, match="no --complete"):
        run(get_provider("punani:"))
    assert not ran.exists()
