# 3D Animal

An animated red fox rendered in the browser with `<model-viewer>`, plus a
TripoSR image-to-3D generator Space and a Vercel-hosted frontend.

## Live deployment

- Viewer on Vercel: https://3d-animal.vercel.app
- Project Space: https://huggingface.co/spaces/SHIRMTRY/3d-animal-space (static mirror)
- Public image-to-3D generator: https://huggingface.co/spaces/tencent/Hunyuan3D-2

The Hugging Face account used for this build cannot create Docker or Gradio
Spaces on free cpu-basic (HTTP 402, PRO required). The live Space is therefore a
static mirror of `public/`. The complete Docker TripoSR generator is in
`space/` and is ready to deploy on PRO or dedicated GPU hardware.

## What ships

- `public/` — static viewer with orbit, zoom, AR, GLB download, and Idle/Walk/Run controls.
- `public/assets/animal.glb` — animated fox mesh (CC0, Quaternius; see `public/assets/CREDITS.md`).
- `space/` — Docker Hugging Face Space running TripoSR, with vendored `tsr/` source.
- `prompt/` — reusable photoreal 3D asset prompt and the filled red fox prompt.
- `scripts/` — local verification, Space-driven generation, and a procedural Idle clip injector.

## Local development

```powershell
npm run dev
node scripts/verify.js
```

`verify.js` starts `serve` on port 3000 when needed and checks `/`,
`/assets.json`, and `/assets/animal.glb`. Set `ALLOW_MISSING_GLB=1` to accept a
404 for the mesh while wiring up the asset.

## Regenerate the prompt

```powershell
py -3 prompt/build_prompt.py prompt/config.example.json
```

The filled prompt is written to `prompt/filled/red-fox.md`.

## Deploy the generator Space

Set `HF_TOKEN` and `HF_USERNAME`, then create the Space and push files:

```powershell
hf auth login --token $env:HF_TOKEN
hf repo create 3d-animal-space --repo-type space --space-sdk docker
hf upload SHIRMTRY/3d-animal-space space . --repo-type space
```

The Docker build installs the pinned dependencies, compiles torchmcubes,
vendors TripoSR under `/app/tsr`, and pre-caches the TripoSR weights.

## Generate a fox GLB from the Space

```powershell
py -3 scripts/generate_fox.py
```

The script creates a reference image with the HF Inference API, calls the
Space through `gradio_client`, validates the GLB with trimesh, and writes it to
`public/assets/animal.glb`.

## Deploy the frontend

`vercel.json` points at `public` with immutable caching for assets.

```powershell
vercel link --yes --project 3d-animal
vercel --prod --yes
```

After the Space is live, replace `__HF_USERNAME__` in `public/assets.json` with
the HF username and redeploy.

## Verification

```powershell
node --check scripts/verify.js
py -3 -m py_compile prompt/build_prompt.py space/app.py
node scripts/verify.js
```

## Credits and limitations

The bundled fox is the CC0 "Fox" by Quaternius from Poly Pizza. It is a
low-poly animated model, not a photorealistic scan. TripoSR produces static
meshes with vertex colors, so the Space cannot ship a fur shader or baked
skeletal animation; the procedural Idle injector is only used when a GLB has no
clips at all.
