"""Evaluate the configured ViT on the CIFAR-10 test split."""
import argparse
import io
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import LABELS, MODEL_ID, VisionModel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/cifar10", help="Dataset cache directory")
    parser.add_argument("--limit", type=int, default=200, help="Number of test images, or 0 for all")
    parser.add_argument("--output", default="data/evaluation.json")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be zero or positive")
    try:
        from torchvision.datasets import CIFAR10
    except ImportError:
        parser.error("Install the optional evaluation dependencies with pip install -r requirements-eval.txt")
    dataset = CIFAR10(root=args.data, train=False, download=True)
    indices = list(range(len(dataset)))
    random.Random(42).shuffle(indices)
    if args.limit:
        indices = indices[:args.limit]
    model = VisionModel()
    confusion = [[0 for _ in LABELS] for _ in LABELS]
    correct = top3 = 0
    for count, index in enumerate(indices, 1):
        image, target = dataset[index]
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        predictions, _, _ = model.analyze(buffer.getvalue())
        truth = dataset.classes[target]
        predicted = predictions[0]["label"]
        confusion[LABELS.index(truth)][LABELS.index(predicted)] += 1
        correct += predicted == truth
        top3 += truth in [p["label"] for p in predictions]
        if count % 25 == 0:
            print(f"Evaluated {count}/{len(indices)}", flush=True)
    report = {"model": MODEL_ID, "dataset": "CIFAR-10 test", "seed": 42,
              "count": len(indices), "top1_accuracy": correct / len(indices),
              "top3_accuracy": top3 / len(indices), "labels": LABELS, "confusion_matrix": confusion}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("count", "top1_accuracy", "top3_accuracy")}, indent=2))
    print(f"Report saved to {output}")


if __name__ == "__main__":
    main()
