# Photorealistic RED FOX — OUTDOOR 3D Asset

Create a realistic, real-time 3D RED FOX for a browser viewer.
Aim for photorealism: natural anatomy, believable fur, and physically based materials. Not stylized, not cartoon-like.

MOTIF
- A fully grown RED FOX standing on all fours, head level, looking forward.
- Dense, slightly coarse fur that reads as individual clumps rather than a smooth painted surface.
- Coat colors: rusty red-orange body, white chest, black-tipped ears and legs, white-tipped tail.
- Anatomy: large triangular ears with black backs and pale inner fur, narrow muzzle, black lower legs and paws (stockings), deep chest, long bushy tail with a white tip.
- Approximate scale: 40 cm at the shoulder, 110 cm from nose to tail tip, with a 40 cm tail.
- Scene units: 1 unit = 1 cm. Y-up, +X forward, origin on the ground directly under the chest.

ENVIRONMENT
- OUTDOOR scene on a 20 m x 20 m grass and dirt ground plane with subtle height variation.
- Soft daylight gradient sky, a distant low-poly tree line, 3-5 rocks, 2 grass tufts, and 1 fallen leaf.
- A clean sightline to the animal and a soft contact shadow under all four paws.

LIGHTING
- soft daylight, keyed by a warm sun from the front-left at 45 degrees, 5500 K, intensity 1.2.
- Fill light at 0.35 intensity, a subtle rim backlight, and a hemisphere ambient light.
- PCFSoft shadows at 2048 resolution, ACESFilmic tone mapping, exposure 1.0.

CAMERA
- Perspective camera, 35 degree field of view.
- Position (120, 90, 150) cm, target (0, 40, 0) cm.
- OrbitControls with minimum distance 100 cm, maximum distance 400 cm, maximum polar angle 85 degrees.
- Idle auto-rotate at 0.5 degrees per second.

ANIMATION
- Exactly these clips, named for web playback: Idle, Walk, Run.
- Idle: 4 second breathing loop with a subtle chest expansion and an occasional ear twitch.
- Walk: 8 second quadruped walk cycle with planted paws and no foot sliding.
- Run: 6 second cycle containing two full strides, with the tail and ears responding to speed.
- Crossfade between clips over 0.4 seconds and loop cleanly.

OUTPUT
- GLB (binary glTF) with embedded PBR materials and a sensible polygon budget for real-time rendering.
- Include a downloadable file and a browser preview with orbit, zoom, AR, and Idle/Walk/Run controls.

