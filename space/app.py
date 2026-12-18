import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

import gradio as gr
import numpy as np
import rembg
import torch
import trimesh
from PIL import Image

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("TRIPOSR_PATH", str(APP_DIR)))

from tsr.system import TSR
from tsr.utils import remove_background, resize_foreground

MODEL_ID = "stabilityai/TripoSR"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

MODEL = None
REMBG_SESSION = None


def load_model():
    global MODEL
    if MODEL is None:
        model = TSR.from_pretrained(
            MODEL_ID,
            config_name="config.yaml",
            weight_name="model.ckpt",
        )
        model.renderer.set_chunk_size(8192)
        model.to(DEVICE)
        MODEL = model
    return MODEL


def get_rembg_session():
    global REMBG_SESSION
    if REMBG_SESSION is None:
        REMBG_SESSION = rembg.new_session()
    return REMBG_SESSION


def prepare_image(image, foreground_ratio):
    cutout = remove_background(image, get_rembg_session())
    cutout = resize_foreground(cutout, float(foreground_ratio))
    array = np.array(cutout).astype(np.float32) / 255.0
    array = array[:, :, :3] * array[:, :, 3:4] + (1.0 - array[:, :, 3:4]) * 0.5
    return Image.fromarray((array * 255.0).astype(np.uint8))


def generate(image, foreground_ratio, mc_resolution):
    if image is None:
        raise gr.Error("Upload an animal photo first.")
    try:
        model = load_model()
        prepared = prepare_image(image, foreground_ratio)
        with torch.no_grad():
            scene_codes = model([prepared], device=DEVICE)
        meshes = model.extract_mesh(
            scene_codes,
            has_vertex_color=True,
            resolution=int(mc_resolution),
        )
        mesh = meshes[0]
        if mesh is None or len(mesh.faces) == 0:
            raise ValueError("TripoSR returned an empty mesh")
        output_path = str(Path(tempfile.mkdtemp(prefix="animal3d-")) / "animal.glb")
        mesh.export(output_path)
        return output_path, output_path
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error(f"Generation failed: {exc}") from exc


MODEL = load_model()

with gr.Blocks(title="3D Animal Space", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        "# 3D Animal Space\n"
        "Upload a fox photo with a clean background. The Space removes the "
        "background, runs TripoSR, and returns a downloadable GLB for the "
        "companion browser viewer."
    )
    gr.Markdown(
        f"Device: `{DEVICE}`. A GPU is strongly recommended. CPU generation "
        "works but is much slower."
    )
    with gr.Row():
        with gr.Column(scale=4):
            image_input = gr.Image(label="Animal photo", type="pil", height=420)
            with gr.Row():
                foreground_ratio = gr.Slider(
                    minimum=0.5,
                    maximum=1.0,
                    value=0.85,
                    step=0.05,
                    label="Foreground ratio",
                )
                mc_resolution = gr.Slider(
                    minimum=128,
                    maximum=320,
                    value=256,
                    step=16,
                    label="Mesh resolution",
                )
            generate_button = gr.Button("Generate GLB", variant="primary")
        with gr.Column(scale=5):
            preview = gr.Model3D(label="Preview", clear_color=[0.04, 0.06, 0.08, 1.0])
            download = gr.DownloadButton(label="Download GLB")

    generate_button.click(
        generate,
        inputs=[image_input, foreground_ratio, mc_resolution],
        outputs=[preview, download],
        api_name="generate",
    )

demo.queue(max_size=4)
demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
