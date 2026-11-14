"""Run bhed on one image with the Cactus engine and print the JSON.

    pip install cactus-compute==4.0.1 pillow
    python usage.py bhed-v1.cact photo.jpg

Tested with cactus-compute 4.0.1. For some images that version of `Mirage.describe` raises an error, because the
engine writes an undefined score as a bare `nan` or, rarely, text that is not valid UTF-8. `describe` below calls the
same engine entry point, returns such scores as `None` and replaces undecodable bytes.
"""
import json
import re
import sys

import cactus
from cactus.agent import mirage as _mirage
from cactus.agent.audio import _options

# Recommended settings: confidence thresholds for objects (`conf`) and for text lines (`text_conf`).
OPTIONS = {"conf": 0.40, "text_conf": 0.35}

# a JSON string literal, or a bare non-finite number the engine may print
_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|(?<![\w.])[+-]?(?:nan|inf(?:inity)?)(?![\w.])', re.I)


def describe(model, image, options=None):
    """Return the engine's JSON for one image (a file path) as a dict; undefined scores become None."""
    rgb, width, height = _mirage._image(image)
    language, keywords = _options(None, None)
    lib = model._bind()
    encoded = json.dumps(OPTIONS if options is None else options).encode("utf-8")
    code = lib.cactus_describe(rgb, width, height, encoded, language, keywords, model._buffer, len(model._buffer))
    if code < 0:
        raise RuntimeError(lib.cactus_last_error().decode("utf-8", "replace"))
    return parse(model._buffer.value)


def parse(buffer):
    """Engine output bytes -> dict. Bare nan/inf scores become None; bytes that are not valid UTF-8 are replaced."""
    text = buffer.decode("utf-8", errors="replace")
    return json.loads(_TOKEN.sub(lambda m: m.group(0) if m.group(0)[0] == '"' else "null", text))


if __name__ == "__main__":
    weights, image = sys.argv[1], sys.argv[2]
    model = cactus.Mirage(weights=weights)      # loads the .cact file
    print(json.dumps(describe(model, image), indent=2, ensure_ascii=False))
