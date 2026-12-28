"""Punani provider: plans through the user's own Punani CLI (`punani --complete`).

`punani:` uses whatever model Punani is set up with; `punani:provider/model`
picks one. Punani holds the keys and no key is passed to it. `--complete` sends
one request with no tools, so the model can only write command lines, which go
through the same safety gate as every other provider.

A Punani without `--complete` would treat the input as a chat with its own
agent, tools and all, so its `--help` must name the flag before anything is sent.
"""

from __future__ import annotations

import asyncio
import base64
import codecs
import json
import os
import tempfile
from pathlib import Path
from typing import AsyncIterator, Sequence

from .base import Frame, Message, ProviderError, StreamTiming, ToolSpec
from .chatgpt import _candidate_dirs, _path_dirs, trusted_executable
from .claude_code import child_env

INSTALL_HINT = (
    "Naga Codex could not find a trusted Punani CLI. Install it (npm i -g punani-powerd) "
    "or set OPENSKYDIVE_PUNANI_BIN to its absolute path."
)
UPDATE_HINT = "This Punani has no --complete mode. Update Punani to use punani: here."


def find_punani(env: dict[str, str] | None = None, home: Path | None = None) -> str | None:
    env = dict(os.environ if env is None else env)
    home = home or Path.home()
    override = env.get("OPENSKYDIVE_PUNANI_BIN")
    if override:
        return trusted_executable(override)
    # nvm's folders are not on the PATH of an app started from Finder.
    nvm = sorted(
        (home / ".nvm/versions/node").glob("v*/bin"),
        key=lambda p: [int(n) if n.isdigit() else 0 for n in p.parent.name[1:].split(".")],
        reverse=True,
    )
    for d in [*_path_dirs(env), *_candidate_dirs(home), *nvm]:
        hit = trusted_executable(Path(d) / "punani")
        if hit:
            return hit
    return None


def punani_env(punani: str) -> dict[str, str]:
    env = child_env()
    # punani is a node script: the node installed next to it has to be found.
    env["PATH"] = os.pathsep.join(filter(None, [str(Path(punani).parent), env.get("PATH")]))
    return env


class PunaniProvider:
    supports_images = True
    supports_audio_in = False

    def __init__(self, model: str = "", config=None) -> None:
        self.model = "" if model == "default" else model
        self.name = f"punani:{self.model}" if self.model else "punani"
        self.timing = StreamTiming()

    async def _start(self, punani: str, args: list[str], cwd: str):
        return await asyncio.create_subprocess_exec(
            punani,
            *args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
            env=punani_env(punani),
        )

    async def stream(
        self,
        messages: list[Message],
        *,
        images: Sequence[Frame] = (),
        tools: Sequence[ToolSpec] = (),
        max_tokens: int = 800,
    ) -> AsyncIterator[str]:
        self.timing = StreamTiming()
        punani = find_punani()
        if not punani:
            raise ProviderError(INSTALL_HINT)
        request = {
            "system": "\n\n".join(m.content for m in messages if m.role == "system"),
            "prompt": "\n\n".join(m.content for m in messages if m.role != "system"),
            "images": [f"data:{f.mime};base64,{base64.b64encode(f.jpeg).decode('ascii')}" for f in images],
        }
        with tempfile.TemporaryDirectory(prefix="openskydive-punani-") as cwd:
            probe = await self._start(punani, ["--help"], cwd)
            helped, _ = await probe.communicate()
            if b"--complete" not in helped:
                raise ProviderError(UPDATE_HINT)
            args = ["--complete", *(["--model", self.model] if self.model else [])]
            proc = await self._start(punani, args, cwd)
            assert proc.stdin and proc.stdout and proc.stderr
            errors = asyncio.create_task(proc.stderr.read())
            try:
                proc.stdin.write(json.dumps(request).encode())
                await proc.stdin.drain()
                proc.stdin.close()
                self.timing.mark_headers()
                decode = codecs.getincrementaldecoder("utf-8")("replace").decode
                while raw := await proc.stdout.read(4096):
                    if chunk := decode(raw):
                        self.timing.mark_token()
                        yield chunk
                if await proc.wait() != 0:
                    detail = (await errors).decode("utf-8", "replace").strip()[-500:]
                    raise ProviderError(f"Punani: {detail or 'the request failed'}")
            finally:
                if proc.returncode is None:
                    proc.kill()
                    await proc.wait()
                errors.cancel()
