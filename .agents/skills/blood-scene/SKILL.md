---
name: blood-scene
description: Build or revise a procedural 3D scene in the Breezy Bay repository. Use for original models, moving assemblies and interactive WebGL 2 scenes delivered as one offline HTML file using Blood and WebAssembly.
---

# Create a 3D scene in Blood

Start at the repository root. Check the local build section in [the README](../../../README.md) for the pinned Blood version and linker. Reuse the installed toolchain when available. Use a new scene for a new subject. Edit the existing scene when the request is a revision.

## Make the first render

1. Choose a slug with lowercase letters, digits and hyphens. Run `python3 tools/build.py --new <slug>` once. It creates `scenes/<slug>.blood` and a standalone page under `dist/<slug>/`. The command refuses to overwrite an existing scene.
2. Replace the starter geometry and motion with the requested subject. Keep a title comment like `// Air Mail` on the first line and `namespace breezy` on the next. [Paper Sun](../../../scenes/paper-sun.blood) is the minimal example. [Air Mail](../../../scenes/air-mail.blood) shows a multi-part assembly and local pivots.
3. Run `python3 tools/build.py --scene <slug> --check` after edits. Open `dist/<slug>/index.html` directly in a WebGL 2 browser. No server is needed.

## Model and animate

- Choose the recognizable silhouette, which pieces move and where each pivots. Keep independent parts in local coordinates. Build indexed meshes once in `sculpt()` and store them in `Artwork`. Reuse one mesh for repeated details.
- Read [geom.blood](../../../src/geom.blood) for the actual primitives. `ball` takes radii, `block` takes full dimensions, `ring` starts in XY, `rod` joins endpoints, `loft` joins elliptical cross sections. Use `0xff5522u32` for sRGB colors. A mesh needs `upload(move geometry,true)` to include its wire indices.
- In `pose(mut parts, art, t, split)`, place rigid parts with `place(mut parts,mesh,transform,0,true)`. Time is in seconds. The eased `split` runs from zero to one and back when the user toggles the assembly. Use it for the main interaction when appropriate. Test reassembly and halfway poses. Use `compose(parent,local)` to keep hinges attached. Keep expensive geometry out of the frame loop.
- Use `action_title(zh, expanded)` for the bilingual button text. Name what the next click will do.
- Frame the subject in `lens(view, split)` with `shot(yaw,pitch,x,y,zoom)`. Angles are radians. Y points up. At yaw zero the eye faces toward negative Z. A useful starting center is (0, 1.5, 0). Fit portrait screens with `view.compact`. Adjust zoom and target as `split` changes. The player adds this change to the user’s current orbit. Parts below Y = −0.908 are clipped by the default fragment shader.
- For custom skies, add `scenes/<slug>.frag` beside the scene. Its interface matches [the studio sky](../../../studio/sky.frag). The shared player handles drag, pinch, reset, wireframe, PNG export, speed, lighting and reduced motion. For another control, keep behavior in Blood and expose only browser primitives through the generated adapter.

## Check the result

Run `python3 tests/scene.py <slug> --screens <output-directory>` with Playwright and Chromium installed. Inspect the actual pictures on desktop and mobile. Check that the subject fills the frame, controls stay clear and separated parts still make sense. Try both scroll and touch zoom. Exercise the requested interaction. Compare two frames of the moving part with the camera still. Fix visible problems and repeat the check. Add a Blood test for a nontrivial motion or geometry invariant.

Return the source paths, standalone HTML and evidence of the views checked. State any unverified behavior. Publishing is a separate step when requested.
