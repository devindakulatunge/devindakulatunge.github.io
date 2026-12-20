---
title: High Fidelity Rough Terrain Outdoor Robotic Simulator
shortTitle: High Fidelity Rough Terrain Outdoor Robotic Simulator
formalTitle: High Fidelity Rough Terrain Outdoor Robotic Simulator
description: Designing a C++ simulation framework that connects robot physics, terrain, rendering and sensor data, with tools to inspect what happens when an experiment goes wrong.
cardDescription: A C++ robotics framework with Chrono physics, native Gaussian rendering, synchronized sensor exports and a command shell for repeatable experiments.
category: Robotics
status: Working prototype · v0.10.2
year: '2026'
updated: '2026-12-20'
order: 1
image: /images/robotsim-december-forest.jpg
imageAlt: Husky A300 on a generated boreal forest trail, with solid tree trunks and Gaussian ground cover.
video: /videos/robotsim-december-preview.mp4
demoVideo: /videos/robotsim-december-highlights.mp4
videoCaptions: /videos/robotsim-december-highlights.vtt
mediaCaption: '18 December 2026 · Edited viewport excerpts from the v0.10.2 walkthrough. Driving intervals retain their recorded speed. Captions describe the scene and operator actions.'
previewLabel: Husky A300 · December 2026
tags:
  [
    C++17,
    Project Chrono 10,
    Unreal Engine 5.9,
    Python,
    Linux,
    Vulkan,
    ZeroMQ,
    CMake,
    Gaussian PLY,
    LAS / LAZ,
  ]
inProgressTags: [Full operator acceptance run, Soil calibration]
role: Software architecture and systems engineering; C++ core, Chrono integration, environment processing, Unreal visualization and RGB capture, Python API, and CLI.
contribution: Designed and implemented the simulation core, physics and environment integration, rendering, Python API and CLI, with diagnostics across their interfaces.
progress: Generated forest, imported Finnish survey terrain and deformable soil demonstrated. Front RGB, rear RGB and 2D LiDAR exports matched the recorded payloads at the same simulation step.
context: Group project · University of Oulu
---

## Building an experiment I can inspect

An outdoor simulator has to connect several kinds of truth: where the robot is, what its wheels touch, what its cameras see and which instant the saved data represents. A convincing scene is only one part of that problem.

I designed and implemented the framework that connects those pieces. The current prototype runs a Husky A300 through a generated forest, terrain reconstructed from Finnish survey data and a deformable soil trail. My focus is making each experiment controllable, observable and repeatable enough to investigate a failure.

The December walkthrough demonstrates the complete path from scene preparation to driving, sensor export, contact inspection and reset. The sections below explain the decisions behind it and the checks I used to judge the results.

## One clock and one physical world

The C++17 core owns simulation time and the run lifecycle. It advances Project Chrono 10 in **2 ms steps**. Chrono calculates chassis motion, wheel motion, contact and soil deformation; Unreal Engine displays the resulting poses and produces the RGB images.

I kept command handling and completed physical states explicit so a rendering delay cannot quietly change which instant a measurement represents. The Python API and command shell connect to the same core through local ZeroMQ. A future GUI can use the same interfaces.

<figure class="simulation-architecture" aria-labelledby="architecture-caption">
  <div class="architecture-node">
    <span class="architecture-label">Experiment interfaces</span>
    <strong>Command shell + Python API</strong>
    <p>Prepare scenes, control runs, export measurements and inspect state.</p>
  </div>
  <p class="architecture-flow">Runtime commands over local ZeroMQ <span aria-hidden="true">↓</span></p>
  <div class="architecture-host">
    <p class="architecture-host-label">Unreal Engine native host</p>
    <div class="architecture-engine-row">
      <div class="architecture-node">
        <span class="architecture-label">Time and lifecycle</span>
        <strong>C++17 core</strong>
        <p>Owns the clock, run identity and completed simulation states.</p>
      </div>
      <div class="architecture-exchange"><span>2 ms step</span><span aria-hidden="true">⇄</span><span>Physical state</span></div>
      <div class="architecture-node">
        <span class="architecture-label">Physical model</span>
        <strong>Project Chrono 10</strong>
        <p>Calculates motion, wheel contact and terrain deformation.</p>
      </div>
    </div>
    <p class="architecture-flow">Completed poses and terrain state <span aria-hidden="true">↓</span></p>
    <div class="architecture-node">
      <span class="architecture-label">Visualization and RGB capture</span>
      <strong>Unreal Engine 5.9 · NVIDIA Vulkan SM5</strong>
      <p>Displays the world and renders independent front and rear camera views.</p>
    </div>
    <p class="architecture-return">Camera output carries the identity and time of the physical state it represents.</p>
  </div>
  <div class="architecture-inputs">
    <div class="architecture-node">
      <span class="architecture-label">Physical geometry</span>
      <strong>Generated maps · LAS/LAZ · OBJ/PLY</strong>
      <p>Terrain and solid obstacles define the surfaces used for contact.</p>
    </div>
    <div class="architecture-node">
      <span class="architecture-label">Visual appearance</span>
      <strong>Gaussian PLY · SPZ import</strong>
      <p>Ground cover adds visual detail through native Gaussian rendering.</p>
    </div>
  </div>
  <figcaption id="architecture-caption">Physical geometry and visual appearance have separate responsibilities. Both must use consistent placement for an experiment to make sense.</figcaption>
</figure>

## Debugging across system boundaries

### Tracing a startup crash to a path length

During the earlier Unreal 5.7.4 integration, a Linux startup failure came from the Chromium helper creating a Unix socket. The generated socket path was **157 bytes**, beyond its supported length. I traced the failure to the temporary directory path and shortened the process-specific `TMPDIR`.

The resulting socket path was **76 bytes**, and socket creation and cleanup passed. I kept this result separate from the remaining browser graphics errors and from the native Vulkan startup checks. Isolating the operating system failure made it possible to investigate the graphics issues independently.

### Separating a loader fix from a rendering result

The earlier LCC plugin integration also exposed an Unreal build identifier mismatch. Regenerating the plugin manifest with Unreal Build Tool restored module loading and shutdown. I treated that as a loader repair and checked scene rendering and camera capture separately.

The project later moved from **Unreal 5.7.4 to 5.9** for native Gaussian PLY support. The December build demonstrates the forest and both RGB views through that native path.

### Reducing a complex scene to a controlled test

When repeated camera images differed in a natural winter scene, I compared it with a small synthetic scene. The controlled scene passed repeated RGB, independent camera, reset and scene replacement checks. Changing Gaussian sorting to the CPU did **not** remove the winter variation.

That comparison narrowed the investigation: a working capture path did not establish repeatability for every environment. I kept scene alignment, visibility and rendering variation as separate questions. The later export checks below measure a different property: whether the data delivered to a client matches what the recorder saved.

## Proving which instant a camera captured

A camera render may finish after the physics step that requested it. I worked on carrying the requested state through capture, returning its identity with the result and rejecting measurements from an old run after reset. The spectator view is a separate inspection tool; it does not stand in for the robot cameras.

In the **18 December v0.10.2 run**, I recorded the forest scene, advanced it in two batches of 100 steps and exported the front RGB, rear RGB and 2D LiDAR measurements. At **step 200, or 0.4 seconds**, all three exports matched their corresponding recorded payloads **byte for byte**.

```text
record start
step 100
step 100
capture camera0 front
capture camera_rear rear
cloud lidar0 scan
record stop
```

This checks that capture, export and recording refer to the same completed measurements. It does not claim that every scene will render identically across separate runs.

<div class="project-visuals">
  <figure>
    <a href="/images/robotsim-december-front.png" aria-label="Open the front camera image from step 200">
      <img src="/images/robotsim-december-front.png" alt="Front RGB camera looking along the forest trail at simulation step 200." width="320" height="240" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Front RGB · step 200</strong> The forward camera measurement from the paused forest run.</figcaption>
  </figure>
  <figure>
    <a href="/images/robotsim-december-rear.png" aria-label="Open the rear camera image from step 200">
      <img src="/images/robotsim-december-rear.png" alt="Rear RGB camera looking towards forest ground cover at simulation step 200." width="320" height="240" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Rear RGB · step 200</strong> A separate view from the same robot state, alongside the 2D LiDAR sample.</figcaption>
  </figure>
</div>

## Making a collision explainable

The walkthrough deliberately drives the Husky into a rock and produces a rollover. I use a contact overlay to expose the ground mesh, solid obstacle shapes and contact markers. The diagnostic display includes the sampled step, its age and the core time, so I can judge how the overlay relates to the current state.

After the collision, I request zero drive, inspect chassis and wheel state, pause the run and change the spectator framing. A stop request only changes the command; physical rest needs a velocity check. Pausing freezes simulation time and cannot prove that the robot has braked.

The `upright` operator command restores a supported pose on fixed rigid ground and leaves the same run paused after a step. `reset` starts a new run at time zero. Keeping these operations distinct makes recovery useful without confusing it with autonomous self-righting or a fresh experiment.

<figure class="project-evidence">
  <a href="/images/robotsim-december-contacts.jpg" aria-label="Open the December physical contact diagnostic view">
    <img src="/images/robotsim-december-contacts.jpg" alt="Husky approaching a rock with a cyan ground mesh, yellow solid obstacle outlines and magenta contact markers. The overlay reports simulation and sample timing." width="1280" height="720" loading="lazy" decoding="async" />
  </a>
  <figcaption>The physical model is visible during inspection: ground triangles, obstacle shapes, contact points and sample timing. Gaussian ground cover does not define collision geometry.</figcaption>
</figure>

## Turning terrain files into reusable experiments

I built the environment workflow around separate preparation and runtime stages. A scene starts as a draft. `scene_report` exposes its terrain, physical objects and appearance; `scene_prepare` validates and saves a revision; selection and launch open that revision with the simulation paused.

Seeded JSON recipes produce reusable terrain, obstacles and waypoints. The demonstrated forest uses **seed 91083, 18 solid tree trunks and four rock outcrops**. A rocky ridge was also generated as a draft. Reusing the recipe, seed and generator reproduces the layout, which gives a useful baseline when changing one experimental condition.

Imported terrain follows the same workflow. For the Finnish survey scene, classified **LAS/LAZ ground points** are selected, cropped, transformed and triangulated. Placement metadata makes the origin and alignment explicit. OBJ and mesh PLY provide another route for terrain and fixed objects.

Gaussian PLY and SPZ supply appearance through a separate import path. The December forest uses **124,520 authored Gaussian points** for ground cover. Those points add visual detail; physical meshes define contact, and the current 2D LiDAR support is limited to static rigid geometry.

## Connecting soil deformation to what the camera sees

On the deformable trail, Chrono's Soil Contact Model changes the ground under wheel load. The Husky leaves tracks and crosses a raised strip, while Unreal displays the updated surface. Reset clears the deformation and begins a new run.

This scene uses RGB cameras. Its soil parameters are illustrative, and snow properties remain uncalibrated. The demonstrated result is the integrated path from wheel contact to visible deformation and reset.

<figure class="project-evidence">
  <a href="/images/robotsim-december-soil.jpg" aria-label="Open the December deformable soil result">
    <img src="/images/robotsim-december-soil.jpg" alt="Husky A300 on a deformable soil trail with two visible tyre tracks across a raised strip." width="1280" height="720" loading="lazy" decoding="async" />
  </a>
  <figcaption>Wheel tracks in the December SCM demonstration. These are simulation results with illustrative soil settings.</figcaption>
</figure>

## My responsibility and the evidence so far

My responsibility covers six components: **C01 core, C02 physics integration, C04 environment, C09 visualization, C10 Python API and C11 CLI**. I designed the architecture and implemented the connections between these parts. The wider group contributes robot modelling, sensors, controls, communication, recording and GUI work; the integrated results depend on those interfaces too.

<div class="project-results" role="region" aria-label="December simulator verification results" tabindex="0">
  <table>
    <caption>Observed results in the 18 December v0.10.2 walkthrough</caption>
    <thead><tr><th scope="col">Area</th><th scope="col">Evidence</th></tr></thead>
    <tbody>
      <tr><th scope="row">Run lifecycle</th><td>Pause held the clock. Reset created a new run at time zero.</td></tr>
      <tr><th scope="row">Sensor data</th><td>Front RGB, rear RGB and 2D LiDAR at step 200 matched the recorded payloads byte for byte.</td></tr>
      <tr><th scope="row">Environment</th><td>Generated forest, imported Finnish survey terrain and deformable soil were driven. The ridge remained a generated draft.</td></tr>
      <tr><th scope="row">Inspection and recovery</th><td>Contact geometry was exposed, the rolled Husky was inspected and operator recovery restored it to its wheels.</td></tr>
      <tr><th scope="row">Deformable ground</th><td>Wheel loading left tracks. Reset cleared them.</td></tr>
    </tbody>
  </table>
</div>

The **7 December MVP test record lists 11 of 12 checks verified**. The remaining M10 check requires a person to complete the full session and confirm that the window and commands stay responsive. The December technical recording keeps that acceptance check open. High fidelity remains the engineering objective, with calibration and broader validation still part of the work.

<details>
  <summary>Earlier prototypes: September to November 2026</summary>
  <p>The September experiments used Project Chrono's Curiosity rover to explore rigid contact, obstacle traversal and generic deformable ground. The November framework used a simple wheeled test robot before the current Husky integration.</p>
  <div class="project-visuals">
    <figure>
      <img src="/images/chrono-rover-obstacle-traversal.jpeg" alt="September Curiosity rover prototype crossing rigid steps." width="566" height="377" loading="lazy" decoding="async" />
      <figcaption>Early physics experiments exposed wheel and suspension behaviour on uneven ground.</figcaption>
    </figure>
    <figure>
      <img src="/images/robotsim-contacts.jpg" alt="November test robot with collision geometry, contact markers and a camera inset." width="1280" height="720" loading="lazy" decoding="async" />
      <figcaption>The earlier framework already exposed physical contact and robot camera output for inspection.</figcaption>
    </figure>
  </div>
</details>

Survey terrain credit: National Land Survey of Finland, laser scanning data 0.5p, [tile W4331B1](https://www.nic.funet.fi/index/geodata/mml/laserkeilaus/2008_latest/2020/W433/1/W4331B1.laz), downloaded 26 November 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ground points were selected, cropped, transformed and triangulated for the demonstration.
