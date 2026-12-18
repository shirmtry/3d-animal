import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "public" / "assets" / "animal.glb"
PROMPT = (
    "photorealistic adult red fox standing on all fours, full body, side three-quarter view, "
    "head level, clean white studio background, no shadow, sharp focus, 8k"
)
MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"


def generate_reference(hf_token):
    try:
        from huggingface_hub import InferenceClient
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Install Pillow and huggingface_hub to generate a reference image") from exc

    client = InferenceClient(model=MODEL_ID, token=hf_token)
    image = client.text_to_image(PROMPT)
    image = image.convert("RGB")
    image.thumbnail((1024, 1024))
    canvas = Image.new("RGB", (1024, 1024), "white")
    canvas.paste(image, ((1024 - image.width) // 2, (1024 - image.height) // 2))
    path = Path(tempfile.mkdtemp(prefix="fox-ref-")) / "fox.png"
    canvas.save(path)
    print(f"Reference image: {path}")
    return path


def prepare_reference(path):
    from PIL import Image

    image = Image.open(path).convert("RGB")
    image.thumbnail((1024, 1024))
    canvas = Image.new("RGB", (1024, 1024), "white")
    canvas.paste(image, ((1024 - image.width) // 2, (1024 - image.height) // 2))
    output = Path(tempfile.mkdtemp(prefix="fox-ref-")) / "fox.png"
    canvas.save(output)
    print(f"Reference image: {output}")
    return output


def run_space(space, image_path, hf_token):
    try:
        from gradio_client import Client
    except ImportError as exc:
        raise RuntimeError("Install gradio_client to call the Space") from exc

    client = Client(space, token=hf_token)
    result = client.predict(str(image_path), 0.85, 256, api_name="/generate")
    candidates = result if isinstance(result, (list, tuple)) else [result]
    for item in candidates:
        candidate = Path(str(item))
        if candidate.exists() and candidate.suffix.lower() in {".glb", ".gltf"}:
            return candidate
    raise RuntimeError(f"Space did not return a GLB: {result}")


def validate(path):
    try:
        import trimesh
    except ImportError as exc:
        raise RuntimeError("Install trimesh to validate the GLB") from exc

    scene = trimesh.load(str(path), force="scene")
    faces = sum(len(geometry.faces) for geometry in scene.geometry.values())
    if faces <= 0:
        raise RuntimeError("GLB contains no faces")
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > 15:
        raise RuntimeError(f"GLB is {size_mb:.2f} MB, over the 15 MB budget")
    print(f"Validated {path} ({faces} faces, {size_mb:.2f} MB)")
    return size_mb


def main():
    parser = argparse.ArgumentParser(description="Generate a fox GLB with the HF Space.")
    parser.add_argument("--image", help="Optional local fox reference image")
    parser.add_argument(
        "--space",
        default=os.environ.get("HF_SPACE")
        or f"{os.environ.get('HF_USERNAME', '')}/3d-animal-space".lstrip("/"),
        help="HF Space repo id (defaults to HF_USERNAME/3d-animal-space)",
    )
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Destination GLB path")
    args = parser.parse_args()

    token = os.environ.get("HF_TOKEN")
    if not token:
        print("Missing env var: HF_TOKEN", file=sys.stderr)
        return 2

    if args.image:
        image_path = prepare_reference(Path(args.image))
    else:
        try:
            image_path = generate_reference(token)
        except Exception as exc:
            print(f"Reference generation unavailable: {exc}", file=sys.stderr)
            print("Use --image with a local fox photo, or use the CC0 GLB fallback.", file=sys.stderr)
            return 3

    try:
        result = run_space(args.space, image_path, token)
    except Exception as exc:
        print(f"Space generation failed: {exc}", file=sys.stderr)
        print("Falling back to the committed CC0 fox GLB is safe.", file=sys.stderr)
        return 4

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(result, output)
    validate(output)
    print(f"Saved {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
