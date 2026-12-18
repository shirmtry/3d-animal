import argparse
import sys
from pathlib import Path

import numpy as np
from pygltflib import (
    Accessor,
    Animation,
    AnimationChannel,
    AnimationChannelTarget,
    AnimationSampler,
    Buffer,
    BufferView,
    GLTF2,
)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GLB = ROOT / "public" / "assets" / "animal.glb"


def pick_node(gltf):
    preferences = ("chest", "torso", "spine", "body")
    for preference in preferences:
        for index, node in enumerate(gltf.nodes):
            if node.name and preference in node.name.lower():
                return index
    for index, node in enumerate(gltf.nodes):
        if node.mesh is not None:
            return index
    return 0


def append_blob(gltf, payload):
    blob = gltf.binary_blob() or b""
    if len(blob) % 4:
        blob += b"\x00" * (4 - len(blob) % 4)
    offset = len(blob)
    blob += payload
    if len(blob) % 4:
        blob += b"\x00" * (4 - len(blob) % 4)
    gltf.set_binary_blob(blob)
    if not gltf.buffers:
        gltf.buffers = [Buffer(byteLength=0)]
    gltf.buffers[0].uri = None
    gltf.buffers[0].byteLength = len(blob)
    return offset, len(payload)


def add_idle(gltf):
    node_index = pick_node(gltf)
    node = gltf.nodes[node_index]
    base = node.scale or [1.0, 1.0, 1.0]

    times = np.array([0.0, 2.0, 4.0], dtype="<f4")
    values = np.array(
        [
            base,
            [component * 1.015 for component in base],
            base,
        ],
        dtype="<f4",
    )

    time_offset, time_length = append_blob(gltf, times.tobytes())
    value_offset, value_length = append_blob(gltf, values.tobytes())

    time_view = len(gltf.bufferViews)
    gltf.bufferViews.append(
        BufferView(buffer=0, byteOffset=time_offset, byteLength=time_length)
    )
    value_view = len(gltf.bufferViews)
    gltf.bufferViews.append(
        BufferView(buffer=0, byteOffset=value_offset, byteLength=value_length)
    )

    time_accessor = len(gltf.accessors)
    gltf.accessors.append(
        Accessor(
            bufferView=time_view,
            byteOffset=0,
            componentType=5126,
            count=len(times),
            type="SCALAR",
            min=[float(times.min())],
            max=[float(times.max())],
        )
    )
    value_accessor = len(gltf.accessors)
    gltf.accessors.append(
        Accessor(
            bufferView=value_view,
            byteOffset=0,
            componentType=5126,
            count=len(values),
            type="VEC3",
        )
    )

    sampler = AnimationSampler(
        input=time_accessor,
        output=value_accessor,
        interpolation="LINEAR",
    )
    channel = AnimationChannel(
        sampler=0,
        target=AnimationChannelTarget(node=node_index, path="scale"),
    )
    animation = Animation(name="Idle", channels=[channel], samplers=[sampler])
    if gltf.animations is None:
        gltf.animations = []
    gltf.animations.append(animation)
    return node_index


def main():
    parser = argparse.ArgumentParser(
        description="Add a procedural 4 second Idle breathing clip to a GLB."
    )
    parser.add_argument(
        "glb",
        nargs="?",
        default=str(DEFAULT_GLB),
        help="Path to the GLB (defaults to public/assets/animal.glb)",
    )
    args = parser.parse_args()

    path = Path(args.glb)
    if not path.is_file():
        print(f"Missing GLB: {path}", file=sys.stderr)
        return 1

    gltf = GLTF2().load(str(path))
    if gltf.animations:
        return 0

    node_index = add_idle(gltf)
    gltf.save(str(path))
    print(f"Added Idle breathing clip to node {node_index} in {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
