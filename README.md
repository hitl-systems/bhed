# bhed

bhed is a small on-device vision model. It takes **one image** and returns **one JSON document** with the scene,
the objects (with boxes and outline masks), the text found in the image (OCR) and the relations between objects.
It ships as a single `.cact` file that runs in the [Cactus](https://github.com/cactus-compute/cactus) engine on CPU.

## Files

| Item | Value |
|---|---|
| File name | `bhed-v1.cact` |
| Size (bytes) | `21,611,043` |
| sha256 | `c53954f7ce3efab3e18f71d754e5378a2d69edae5cf30450bc8b3656e7f30344` |
| Pinned revision | `8da70b1936c68f26196b7d4f53b09933affc533d` |
| Weights | https://huggingface.co/hitl-systems/bhed |

Verify the download before use:

```sh
sha256sum bhed-v1.cact   # must print the sha256 above
```

## Run it

```sh
pip install cactus-compute==4.0.1 pillow
python examples/usage.py bhed-v1.cact photo.jpg
```

```python
import cactus
from usage import describe          # examples/usage.py

model = cactus.Mirage(weights="bhed-v1.cact")
result = describe(model, "photo.jpg")     # dict; uses the recommended settings
```

**Recommended settings:** `{"conf": 0.40, "text_conf": 0.35}` (confidence thresholds for objects and for text lines).
`examples/usage.py` passes them by default, and the results below were measured with them.

Tested with `cactus-compute` 4.0.1. The engine downloads and caches its runtime binaries on first use. With that version,
`Mirage.describe` raises an error on some images, because the engine writes an undefined score as a bare `nan` or, rarely,
text that is not valid UTF-8; `describe` in `examples/usage.py` calls the same engine entry point, returns such scores as
`null` and replaces undecodable bytes.

## Input

One RGB image (a file path in `examples/usage.py`). There is no text prompt.

## Output

A JSON object with these top-level keys:

| Key | Content |
|---|---|
| `scene` | object of short scene attributes (for example background, style) |
| `objects` | list of `{id, name, bbox, score, mask, position, description}`; `bbox` is `[x1, y1, x2, y2]`, `mask` is a flat polygon `[x1, y1, x2, y2, ...]`, `score` is a confidence in 0..1 (or `null` when undefined), `description` is an object of free attributes |
| `regions` | list of region entries (may be empty) |
| `text` | list of `{string, bbox, score}`, one per text line found |
| `relations` | list of relations between object ids (may be empty) |
| `events` | list of event entries (may be empty) |
| `reasoning` | short free-text summary string |

Object names are open vocabulary: they are not restricted to a fixed class list.

Illustrative output (structure only, abbreviated):

```json
{
  "scene": {"background": "...", "style": "..."},
  "objects": [
    {"id": 1, "name": "...", "bbox": [0, 0, 0, 0], "score": 0.0,
     "mask": [0, 0, 0, 0, 0, 0], "position": "...", "description": {"color": "..."}}
  ],
  "regions": [],
  "text": [{"string": "...", "bbox": [0, 0, 0, 0], "score": 0.0}],
  "relations": [],
  "events": [],
  "reasoning": "..."
}
```

## Results

Fact-level F1 (%), higher is better, measured in the Cactus engine on x86 CPUs with the recommended settings (`conf` 0.40, `text_conf` 0.35).
An object counts when its name matches the reference label (synonyms allowed) and its box overlaps the reference box with IoU of at least 0.5. A text line counts when its box overlaps with IoU of at least 0.5 and its character error rate is at most 0.2. A relation counts when subject, predicate and object all match.
Mirage, the model bhed is derived from, was run in the same engine on the same images, once with the same settings and once with its default settings.

| Evaluation set | Images | Scored facts | bhed v1 | Mirage, same settings | Mirage, default settings |
|---|---|---|---|---|---|
| COCO val2017 | 5,000 | objects | 24.8 | 21.4 | 18.0 |
| Objects365 val (5,000-image sample) | 5,000 | objects | 15.6 | 13.2 | 11.7 |
| TextOCR val | 3,124 | text lines | 22.6 | 22.6 | 22.3 |
| HierText val | 1,724 | text lines | 20.5 | 20.5 | 20.6 |
| PSG test | 2,170 | relations | 1.2 | 1.2 | 1.5 |
| **Mean of the five** | | | **17.0** | 15.8 | 14.8 |

Difference of the mean: +1.2 points against Mirage at the same settings (95% interval +1.1 to +1.3) and +2.1 points against Mirage at its default settings (95% interval +2.0 to +2.3); intervals from a paired bootstrap over images.

File size: 21.6 MB (Mirage: 21.6 MB). Median time per image: 4.96 s against 5.11 s for Mirage (ratio 0.97), measured over 14,848 images on 4-core Intel Xeon 2.2 GHz cloud CPUs; the two models ran on different machines of that class.

Limits seen in this measurement:

- bhed returned no object at all for 161 of 15,408 engine outputs (1.0%; Mirage at the same settings: 78, 0.5%), and for 1 image its output could not be decoded and was counted as empty.
- Outline masks overlap the reference masks slightly less than Mirage's on COCO val2017: mean IoU over matched objects 71.3 against 71.9.
- Text lines and relations are unchanged from Mirage; the gain is in objects.
- The numbers hold for the recommended settings. bhed was not measured on these sets at the engine's default settings.

The measurement is our own and is not the official metric of any of these datasets, so the numbers are comparable only within this table. Known weak spots, shared with Mirage: small objects, small or dense text, and relations.

## Licence

The bhed weights are licensed under [CC BY-NC-SA 4.0](LICENSE): attribution, non-commercial use only, share-alike.
Attribution to the original work and the full third-party licence text are in [NOTICE](NOTICE) and
[LICENSE-APACHE-MIRAGE](LICENSE-APACHE-MIRAGE).
