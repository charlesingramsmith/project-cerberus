"""Make models/dog_breeds.onnx and data/photo_id_head.csv, the model behind Photo ID.

Run by hand (the app never runs this; it only loads the .onnx file). It needs TensorFlow
and scikit-learn, which the app doesn't, so use a separate virtual environment:

    python -m venv .venv-model
    .venv-model/Scripts/python.exe -m pip install tensorflow-cpu tf2onnx scikit-learn pandas pillow
    git clone --depth 1 https://github.com/AtharvaTaras/Dog-Breeds-Dataset ../dog-photos
    .venv-model/Scripts/python.exe scripts/train_photo_id_model.py ../dog-photos

How it works, in two layers:

1. Keras's MobileNetV3Large, trained on ImageNet (1,000 kinds of thing, including 118
   dog breeds, classes 151-268). It's kept as it is. Its 1,000 scores still decide whether
   there's a dog in the photo at all, and its dog classes give a second opinion
   (data/photo_id_breeds.csv says which class is which of our breeds).
2. Our own "breed layer" on top: a simple logistic regression that reads the model's
   1,280 numbers describing the photo (plus its 118 dog-class scores) and picks one of
   our breeds. It's trained here on the Dog-Breeds-Dataset photos (about 35 per breed, CC BY
   4.0), using data/photo_id_training.csv to say which of its folders is which of our
   breeds. A breed with no folder there isn't in the layer (the ImageNet classes may still
   know it).

Before saving, it holds back a fifth of each breed's photos to measure how often the right
breed is in the top 3 (the roadmap's bar is 8 in 10), then trains on all of them.

The saved model takes a 224 x 224 RGB photo with values from 0 to 255 and returns two
outputs: "imagenet" (1,000 probabilities) and "breeds" (one probability per row of
data/photo_id_head.csv). logic.breed_guesses mixes the two.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import tensorflow as tf
import tf2onnx
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from cerberus import logic  # noqa: E402

MODEL_OUT = ROOT / "models" / "dog_breeds.onnx"
HEAD_OUT = ROOT / "data" / "photo_id_head.csv"
TRAINING_CSV = ROOT / "data" / "photo_id_training.csv"
STRENGTH = 0.01  # logistic regression's C: smaller = simpler layer, less overfitting
TINY = 1e-6  # keeps log() away from zero


def dog_classes() -> list[int]:
    return sorted(logic.load_photo_id_breeds(logic.PHOTO_ID_BREEDS_CSV.read_text("utf-8")))


def training_photos(photos_dir: Path) -> list[tuple[str, Path]]:
    """(our breed, photo file) for every photo in the folders data/photo_id_training.csv names."""
    out = []
    with TRAINING_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for folder in filter(None, row["folders"].split(";")):
                out += [(row["breed"], p) for p in sorted((photos_dir / folder).glob("*"))
                        if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    return out


def build_backbone():
    """MobileNetV3Large, answering (1,280 numbers describing the photo, 1,000 scores)."""
    model = tf.keras.applications.MobileNetV3Large(weights="imagenet",
                                                   include_preprocessing=True)
    describe = tf.keras.layers.Flatten()(model.get_layer("activation_20").output)
    return tf.keras.Model(model.input, [describe, model.output])


def layer_inputs(describe, scores, dogs):
    """What the breed layer reads: the description plus the log of each dog-class score."""
    return np.hstack([describe, np.log(scores[:, dogs] + TINY)])


def read_photos(backbone, photos):
    """Layer inputs for each photo and its mirror image (twice the examples for free)."""
    dogs, rows, labels, groups = dog_classes(), [], [], []
    for n, (breed, path) in enumerate(photos):
        try:
            pixels = logic.photo_id_pixels(path.read_bytes())
        except ValueError:
            continue
        describe, scores = backbone.predict(np.concatenate([pixels, pixels[:, :, ::-1]]),
                                            verbose=0)
        rows.append(layer_inputs(describe, scores, dogs))
        labels += [breed, breed]
        groups += [n, n]
        if n % 500 == 0:
            print(f"  read {n} of {len(photos)} photos", flush=True)
    return np.concatenate(rows), np.array(labels), np.array(groups)


def train(x, y):
    """The breed layer, with the scaling of each input folded into its weights."""
    mean, spread = x.mean(0), x.std(0) + TINY
    layer = LogisticRegression(C=STRENGTH, max_iter=3000).fit((x - mean) / spread, y)
    weights = layer.coef_ / spread
    bias = layer.intercept_ - weights @ mean
    return list(layer.classes_), weights.astype(np.float32), bias.astype(np.float32)


def top3_rate(breeds, weights, bias, x, y) -> float:
    logits = x @ weights.T + bias
    top3 = np.argsort(-logits, axis=1)[:, :3]
    right = np.array([breeds.index(b) for b in y])
    return float((top3 == right[:, None]).any(axis=1).mean())


def held_out_check(x, y, groups) -> None:
    rng = np.random.default_rng(0)
    test = set()
    for breed in sorted(set(y)):
        ids = sorted(set(groups[y == breed]))
        rng.shuffle(ids)
        test |= set(ids[:max(1, len(ids) // 5)])
    held = np.array([g in test for g in groups])
    breeds, weights, bias = train(x[~held], y[~held])
    first = held & (np.arange(len(y)) % 2 == 0)  # not the mirror copies
    print(f"Held-out photos: right breed in the top 3 "
          f"{top3_rate(breeds, weights, bias, x[first], y[first]):.0%} of the time")


def save(backbone, breeds, weights, bias) -> None:
    dogs, w = np.array(dog_classes()), np.ascontiguousarray(weights.T)
    spec = (tf.TensorSpec((None, 224, 224, 3), tf.float32, name="image"),)

    @tf.function(input_signature=spec)
    def classify(image):
        # made inside the function so they're saved in the model, not asked for as inputs
        dogs_t, w_t, b_t = tf.constant(dogs), tf.constant(w), tf.constant(bias)
        describe, scores = backbone(image, training=False)
        inputs = tf.concat([describe, tf.math.log(tf.gather(scores, dogs_t, axis=1) + TINY)],
                           axis=1)
        return {"imagenet": scores, "breeds": tf.nn.softmax(inputs @ w_t + b_t)}

    MODEL_OUT.parent.mkdir(exist_ok=True)
    tf2onnx.convert.from_function(classify, input_signature=spec, opset=17,
                                  output_path=str(MODEL_OUT))
    with HEAD_OUT.open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["index", "breed"])
        out.writerows(enumerate(breeds))
    print(f"Saved {MODEL_OUT} ({MODEL_OUT.stat().st_size / 1e6:.0f} MB) "
          f"and {HEAD_OUT} ({len(breeds)} breeds)")


def main(photos_dir: Path) -> None:
    photos = training_photos(photos_dir)
    print(f"{len(photos)} photos of {len({b for b, _ in photos})} breeds")
    backbone = build_backbone()
    x, y, groups = read_photos(backbone, photos)
    held_out_check(x, y, groups)
    save(backbone, *train(x, y))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
