# bhed

**Turn any image into structured JSON, on your own CPU.**

bhed is a 23 MB vision model. One image in, one JSON document out: the objects with boxes and outlines, the text in the
image, and the scene. It runs locally on [latai](https://github.com/hitl-systems/latai), with no network call.

```sh
latai install bhed-v1.1.gguf
latai run bhed --image photo.jpg
```

![bhed output drawn on a photo: outlines and boxes for the shuttle, crowd, tents and trees, and the text "United States"](https://huggingface.co/hitl-systems/bhed/resolve/main/demo.jpg)

*Unedited bhed v1.1 output on a 1280×856 photo: 10 objects with outlines and one text line, in 1.8 s on a 4-thread x86
CPU with networking switched off. Not perfect: the shuttle comes back as "airplane" and a few people as "tree".
Photo: NASA/George Shelton (KSC-07pd1292), NASA Image and Video Library; NASA does not endorse bhed.*

The same output, long outlines shortened:

```text
{
 "scene": {"setting": "airport", "weather": "cloudy", "time_of_day": "day", "sky": "overcast"},
 "objects": [
  {"id": 1, "name": "airplane", "bbox": [176, 104, 833, 465], "score": 0.666,
   "mask": [[746, 103, 658, 233, 650, 256, 648, 267, …]], "position": "center", "description": {"color": "white", "size": "large"}},
  …
 ],
 "text": [{"string": "United States", "bbox": [526, 350, 651, 380], "score": 0.362}],
 …
}
```

## The usual way

Getting structured data out of a photo usually means uploading it to a cloud vision API, running a large
vision-language model and parsing its prose, or wiring a detector, an OCR engine and a segmenter together with glue code.

## A lighter way

One signed file. One local call. One JSON document.

### Vision in 23 MB

| | |
|---|---|
| Model | one GGUF file, 23,059,520 bytes |
| Hardware | CPU only, no GPU |
| Runtime | latai 0.2.0 or later |

### Your images stay on your machine

bhed runs inside latai on your own computer. Nothing is uploaded, and the run needs no network. latai checks the pack's
signature before it installs it, so you know the file is the one we published.

### One image in, one JSON out

Objects with boxes and outline polygons, every line of text with its box, and the scene, in a single call. Object names
are open vocabulary, not a fixed class list.

## Get started

1. Install latai 0.2.0 or later from [its releases](https://github.com/hitl-systems/latai). `latai status` prints its
   data directory.
2. Download `bhed-v1.1.gguf`, `bhed-v1.1.gguf.minisig` and `bhed.pub` from [Hugging Face](https://huggingface.co/hitl-systems/bhed/tree/main) into one folder.
3. Trust the bhed key once, then install and run:

```sh
mkdir -p "<data dir>/keys/packs" && cp bhed.pub "<data dir>/keys/packs/"
latai install bhed-v1.1.gguf
latai run bhed --image photo.jpg
```

`--image` takes JPEG, PNG or PPM. Tune detection with `--image-options '{"conf":0.40,"text_conf":0.35}'` (the defaults).
Add `--json` for the full response with timings.

## Results

F1 (%), our own measurement on Linux x86_64 with the default thresholds; not the official metric of these benchmarks.

| Benchmark | Scored | bhed v1.1 |
|---|---|---|
| COCO val2017 | objects | 25.7 |
| Objects365 val | objects | 14.8 |
| TextOCR val | text lines | 23.8 |
| HierText val | text lines | 21.6 |
| PSG test | relations | 1.5 |

Median time per image: 3.8 s on a 4-core 2.2 GHz cloud CPU. bhed is built for batch and offline work, not real-time
video. Weak spots: small objects, small or dense text, and relations.

## Output reference

| Key | Content |
|---|---|
| `scene` | short scene attributes |
| `objects` | `{id, name, bbox, score, mask, position, description}`; `bbox` is `[x1, y1, x2, y2]`, `mask` a list of polygons `[x1, y1, x2, y2, …]` |
| `text` | `{string, bbox, score}`, one per text line |
| `relations` | relations between object ids (may be empty) |
| `regions`, `events` | further entries (may be empty) |
| `reasoning` | short summary string |

Coordinates are on a 0–1000 scale of the image: multiply x by width / 1000 and y by height / 1000 to get pixels.

## Files

On [Hugging Face](https://huggingface.co/hitl-systems/bhed/tree/main).

| File | sha256 |
|---|---|
| `bhed-v1.1.gguf` | `dfdf7a1e1a9ac8fa313d3fb42e2407a6a8dd6173acb9f697d741eefeed0fbf48` |
| `bhed-v1.1.gguf.minisig` | signature of the model file |
| `bhed.pub` | publisher key |

## Licence

The bhed weights are licensed under [CC BY-NC-SA 4.0](LICENSE): attribution, non-commercial use only, share-alike.
Third-party notices ship with the model ([NOTICE](https://huggingface.co/hitl-systems/bhed/blob/main/NOTICE)).
