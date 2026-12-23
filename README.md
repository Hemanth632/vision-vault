# Vision Vault

A local computer vision workspace for classifying, organizing and retrieving images with a Vision Transformer (ViT). Built from the supplied Vision Vault project brief.

## Features

- Classify JPEG, PNG and WebP images using a pretrained CIFAR-10 ViT Small model.
- View the top three predictions and their softmax scores.
- Save images to a local SQLite vault, edit names and tags, search, filter and remove entries.
- Find related images using cosine similarity of ViT embeddings. Curated sample illustrations use category and tag similarity because they have no model embeddings.
- Evaluate the model on the CIFAR-10 test set and export accuracy and a confusion matrix.
- Responsive interface with six original sample illustrations. The samples have manually assigned categories and do not represent model predictions.

## Run locally

Use Python 3.11 or 3.12. From the project folder, create a virtual environment and install the dependencies.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

### macOS or Linux

```bash
python3.11 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Use `--port 8080` to choose another port. The first analysis downloads model weights from Hugging Face and may take several minutes. The application runs inference on the CPU. Subsequent analyses reuse the loaded model.

The vault is stored in `data/vault.sqlite3`. The model is cached by the Hugging Face libraries outside the project. Both the database and local environments are excluded from Git.

## How it works

The browser sends an image to the local Python server. Pillow decodes and normalizes it, and the pretrained ViT produces class scores and a normalized final-layer classification-token embedding. The server stores the image, predictions, embedding and editable metadata in SQLite when you save it. Similarity compares embeddings with cosine similarity and uses category and tag overlap for curated samples.

The model recognizes ten CIFAR-10 classes, so predictions for other subjects can be misleading. Softmax scores are model scores and do not establish real-world accuracy. The app uses pretrained weights and does not train a model from scratch.

## Evaluate

Install the optional evaluation dependencies in the same environment.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-eval.txt
.\.venv\Scripts\python.exe scripts/evaluate.py --limit 200
```

On macOS or Linux, use `./.venv/bin/python` in place of the Windows executable. The script downloads the CIFAR-10 test dataset, samples deterministically and writes `data/evaluation.json`. Use `--limit 0` for the full test set. CPU evaluation can take a long time.

## Tests

The standard-library tests exercise the local API, sample assets, metadata, similarity and image lifecycle using a model stub. An optional smoke test runs the real model and checks its outputs.

```bash
python -m unittest discover -s tests -v
```

To include the real-model test on Windows PowerShell, set `$env:VISION_VAULT_MODEL_TEST="1"` before running the tests in your virtual environment. The first run downloads the pinned model revision.

To regenerate the original SVG illustrations, run `python scripts/generate_art.py`.

## Project structure

```text
app.py                 Local HTTP API, SQLite storage and ViT inference
static/                Browser interface and original SVG illustrations
scripts/generate_art.py  Illustration generator
scripts/evaluate.py     CIFAR-10 evaluation
tests/test_app.py       API and storage tests
```

## References

- [Pretrained ViT Small CIFAR-10 model](https://huggingface.co/MF21377197/vit-small-patch16-224-finetuned-Cifar10) · Apache 2.0 model license
- [Vision Transformer paper](https://arxiv.org/abs/2010.11929)
- [CIFAR-10 dataset](https://www.cs.toronto.edu/~kriz/cifar.html)
