import argparse
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "template.md"
DEFAULT_CONFIG_PATH = BASE_DIR / "config.example.json"
REQUIRED_KEYS = (
    "animal",
    "environment",
    "colors",
    "height_cm",
    "length_cm",
    "lighting",
    "animation",
)


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return slug or "animal"


def render(config):
    missing = [key for key in REQUIRED_KEYS if key not in config]
    if missing:
        raise ValueError("missing config keys: " + ", ".join(missing))

    animation = config["animation"]
    if isinstance(animation, (list, tuple)):
        animation_text = ", ".join(str(item).strip() for item in animation)
    else:
        animation_text = str(animation).strip()

    values = {
        "ANIMAL": str(config["animal"]).strip(),
        "ENVIRONMENT": str(config["environment"]).strip(),
        "COLORS": str(config["colors"]).strip(),
        "HEIGHT": str(config["height_cm"]).strip(),
        "LENGTH": str(config["length_cm"]).strip(),
        "LIGHTING": str(config["lighting"]).strip(),
        "ANIMATION": animation_text,
    }

    text = TEMPLATE_PATH.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("[" + key + "]", value)

    leftover = sorted(set(re.findall(r"\[([A-Z_]+)\]", text)))
    if leftover:
        raise ValueError("unfilled template placeholders: " + ", ".join(leftover))
    return text, animation_text


def main():
    parser = argparse.ArgumentParser(
        description="Fill the 3D animal prompt template from a JSON config."
    )
    parser.add_argument(
        "config",
        nargs="?",
        default=str(DEFAULT_CONFIG_PATH),
        help="Path to a JSON config (defaults to config.example.json)",
    )
    parser.add_argument(
        "--out",
        help="Output Markdown path (defaults to filled/<animal-slug>.md)",
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    text, animation = render(config)

    if args.out:
        out_path = Path(args.out)
    else:
        out_path = BASE_DIR / "filled" / f"{slugify(config['animal'])}.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text + "\n", encoding="utf-8")
    print(f"Wrote {out_path} (animations: {animation})")


if __name__ == "__main__":
    main()
