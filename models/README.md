# Models

`dog_breeds.onnx` is the Photo ID model, made by `scripts/train_photo_id_model.py`
(its docstring says how to run it). About 23 MB. The app runs it with `onnxruntime` in
`cerberus/photo_id.py`.

It has two layers:

- **MobileNetV3Large trained on ImageNet** (Keras's pretrained weights), unchanged. Its
  1,000 scores say whether there's a dog at all, and `data/photo_id_breeds.csv` says which
  of its 118 dog classes are which of our breeds.
- **Our own breed layer**: a logistic regression on top of the model's description of the
  photo, trained on about 35 photos per breed from the
  [Dog-Breeds-Dataset](https://github.com/AtharvaTaras/Dog-Breeds-Dataset) on GitHub.
  `data/photo_id_training.csv` says which of its folders are which of our breeds, and
  `data/photo_id_head.csv` lists the layer's breeds in order.

Together they know 181 of our 191 breeds. On held-out photos the right breed was in the
top 3 about 95% of the time.

Licences: Keras and its pretrained weights are Apache 2.0; the weights were trained on
ImageNet, whose images are for non-commercial research and education. The breed photo set
is published under CC BY 4.0 (credit: Atharva Taras, Dog-Breeds-Dataset), though its
photos were gathered from the web. That's fine for this free portfolio app; check again
before any paid launch.
