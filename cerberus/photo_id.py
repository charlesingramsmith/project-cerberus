"""Photo ID: run the dog breed model on a photo (see the Photo ID section in logic.py).

The model is a small ready-made image classifier (MobileNetV3, trained on ImageNet) with
our own breed layer on top, made by scripts/train_photo_id_model.py, saved as
models/dog_breeds.onnx and run with ONNX Runtime, so the app needs no deep-learning
framework. It runs on the app's own server: photos never go to another company.
"""
from __future__ import annotations

from pathlib import Path

from cerberus import logic


class PhotoID:
    """The loaded model plus the lists of which of its scores are which of our breeds.

    It holds no member data, so one copy can be shared by everyone (st.cache_resource).
    """

    def __init__(self, model_path: Path = logic.PHOTO_ID_MODEL,
                 breeds_csv: Path = logic.PHOTO_ID_BREEDS_CSV,
                 head_csv: Path = logic.PHOTO_ID_HEAD_CSV):
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = 1  # small model; be gentle on the shared server
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(model_path), options,
                                            providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.class_breeds = logic.load_photo_id_breeds(breeds_csv.read_text(encoding="utf-8"))
        self.head_breeds = logic.load_photo_id_head(head_csv.read_text(encoding="utf-8"))

    @property
    def known_breeds(self) -> set[str]:
        """Every breed Photo ID can suggest."""
        return {b for b in self.class_breeds.values() if b} | set(self.head_breeds)

    def scores(self, photo: bytes):
        """(the 1,000 ImageNet scores, our breed layer's scores); each adds up to 1.
        Raises ValueError if the file isn't an image."""
        pixels = logic.photo_id_pixels(photo)
        out = dict(zip((o.name for o in self.session.get_outputs()),
                       self.session.run(None, {self.input_name: pixels})))
        return out["imagenet"][0], out["breeds"][0]

    def probabilities(self, photo: bytes):
        """The ImageNet score for each of its 1,000 classes (they add up to 1)."""
        return self.scores(photo)[0]

    def guesses(self, photo: bytes, top: int = 3) -> logic.PhotoGuesses:
        imagenet, head = self.scores(photo)
        return logic.breed_guesses(imagenet, self.class_breeds, top, head, self.head_breeds)
