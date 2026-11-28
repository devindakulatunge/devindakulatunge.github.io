---
title: High Fidelity Rough Terrain Outdoor Robotic Simulator
shortTitle: High Fidelity Rough Terrain Outdoor Robotic Simulator
formalTitle: High Fidelity Rough Terrain Outdoor Robotic Simulator
description: Building a physics driven platform for repeatable robot experiments on rough terrain, soft ground, and snow, using a native C++ framework, Project Chrono, and Unreal Engine.
cardDescription: A native robotics simulation platform combining physics, realistic environments, and independent sensor rendering for rough terrain robotics.
category: Robotics
status: Working prototype · Active development
year: '2026'
updated: '2026-11-28'
order: 1
image: /images/robotsim-prototype.jpg
imageAlt: Earlier November framework prototype showing a simple wheeled test robot, terrain, obstacles, and its camera view in Unreal Engine.
video: /videos/robotsim-demo.mp4
demoVideo: /videos/robotsim-demo.mp4
mediaCaption: 'Early framework demonstration · November 2026. This recording uses a simple test robot; the current Husky integration is described below.'
previewLabel: Early framework demo · Nov 2026
tags: [C++, Project Chrono, Unreal Engine 5, Python, Linux, Vulkan, ZeroMQ, CMake, Clang/LLVM]
inProgressTags: [LAS/LAZ terrain, SCM terrain, Gaussian splatting, SPZ / LCC]
role: Software architecture and systems engineering; core C++ framework, Chrono integration, environment processing, Unreal visualization and RGB capture, Python API, and CLI.
contribution: Designed the architecture and developed the simulation core, physics and environment integration, visualization, Python API, and CLI.
progress: Actual Husky CAD, Chrono driven motion, and independent requested state RGB are established in the ordinary rendering pipeline. Terrain validation and Gaussian environment integration are ongoing.
context: Group project · University of Oulu
---

## Why rough terrain matters

An outdoor robot meets surfaces that change under its wheels. On soft ground or snow, a wheel can sink, slip, or leave a rut. A rigid surface can help test basic movement, but it cannot capture all of those interactions.

Our goal is a high fidelity environment for repeatable outdoor robot experiments, where physical motion and sensor output describe the same world. High fidelity is the design objective; calibration and validation are still part of the work.

This is a University of Oulu group project. I designed the architecture and work on the framework that connects the physics, environment, visualization, and user interfaces.

## The architecture I designed

The native C++ core owns the simulation clock, commands, and run lifecycle. Project Chrono calculates motion, contact, and terrain interaction. Unreal Engine hosts the native framework, displays completed physical states, and supplies independent RGB camera images.

Keeping those responsibilities clear matters. The renderer follows the physical model, while Python and the CLI control it through reusable interfaces. A future GUI can use those interfaces as another client.

<figure class="simulation-architecture" aria-labelledby="architecture-caption">
  <div class="architecture-clients">
    <div class="architecture-node">
      <span class="architecture-label">External clients</span>
      <strong>Python API + CLI</strong>
      <p>Configure and control the same simulation through public interfaces.</p>
    </div>
    <div class="architecture-node architecture-planned">
      <span class="architecture-label">Planned external client</span>
      <strong>GUI</strong>
      <p>A user interface for the existing run, with no separate simulation clock.</p>
    </div>
  </div>
  <p class="architecture-flow">Commands through public interfaces <span aria-hidden="true">↓</span></p>
  <div class="architecture-host">
    <p class="architecture-host-label">Unreal Engine native host</p>
    <div class="architecture-engine-row">
      <div class="architecture-node">
        <span class="architecture-label">Time and lifecycle authority</span>
        <strong>Native C++ core</strong>
        <p>Owns the clock, run lifecycle, and completed simulation state.</p>
      </div>
      <div class="architecture-exchange"><span>Step</span><span aria-hidden="true">⇄</span><span>Physical state</span></div>
      <div class="architecture-node">
        <span class="architecture-label">Physical authority</span>
        <strong>Project Chrono</strong>
        <p>Calculates robot motion, contact, and terrain interaction.</p>
      </div>
    </div>
    <p class="architecture-flow">Completed state <span aria-hidden="true">↓</span></p>
    <div class="architecture-node">
      <span class="architecture-label">Ordinary rendering pipeline</span>
      <strong>Unreal visualization + independent RGB</strong>
      <p>Shows the actual Husky CAD and captures the requested physical state.</p>
    </div>
    <p class="architecture-return">Camera images return to the core with the state and time they belong to.</p>
  </div>
  <div class="architecture-inputs">
    <div class="architecture-node architecture-planned">
      <span class="architecture-label">Physical input · Validation ongoing</span>
      <strong>LAS/LAZ → geometry → Chrono</strong>
      <p>Terrain processing supplies the physical surface used for contact.</p>
    </div>
    <div class="architecture-node architecture-planned">
      <span class="architecture-label">Visual input · Integration ongoing</span>
      <strong>SPZ → LCC → Unreal</strong>
      <p>Gaussian scene appearance. Functional rendering and camera checks are next.</p>
    </div>
  </div>
  <figcaption id="architecture-caption">One physical simulation, hosted inside Unreal. Physical geometry and Gaussian appearance follow separate input paths. Dashed boxes identify planned work or ongoing integration and validation.</figcaption>
</figure>

A camera image also has to match the state it was requested for, even when rendering takes longer than a physics step. I worked on carrying that state through capture and returning the image to the core, including rejecting old images after a reset.

That state reference also makes failures easier to investigate. A wrong camera image can come from the robot pose, scene alignment, or the capture handoff. Keeping the physical state and capture identity explicit gives me a way to inspect each boundary separately, instead of judging correctness from the main viewport alone.

## One environment, two jobs

The ground must do two different jobs: support physical contact and provide a convincing view for the camera. A detailed visual scene alone does not define the surface a wheel touches.

I separate LAS/LAZ terrain processing, which prepares physical geometry, from SPZ Gaussian appearance, which is being integrated through LCC and Unreal. Keeping the paths separate lets us work on the visible environment while preserving control of the physical model. Bringing them into alignment and validating the result remain part of the integration work.

## What I worked on

My role spans software architecture and systems engineering, with responsibility for six components:

- **Simulation core:** the C++ framework, simulation clock, completed states, and starting, pausing, stepping, resetting, and closing a run.
- **Physics integration:** connecting Chrono motion, contact, and terrain interaction to that framework.
- **Environment processing:** preparing terrain and object data, including units and origins, so the physical and visual worlds can line up.
- **Unreal visualization and RGB:** hosting the native framework, displaying robot poses, and returning camera images tied to a requested state.
- **Python API:** reusable interfaces for configuration, control, capture, and inspection.
- **CLI:** terminal access to the same operations for experiments and demonstrations.

The wider team works on robot modeling, sensors, controls, communication, recording, GUI, and testing. My integration work also involves checking the contracts where those components meet.

## Early physics prototypes

The September 2026 proposal explored these questions with Project Chrono’s Curiosity rover. These are early project experiments, separate from the current Husky integration. The deformable ground uses generic SCM terrain, not calibrated snow.

<div class="project-visuals early-physics-gallery">
  <figure>
    <a href="/images/chrono-rover-flat-terrain.jpeg" target="_blank" rel="noopener noreferrer" aria-label="Open the early Curiosity rover rigid terrain prototype">
      <img src="/images/chrono-rover-flat-terrain.jpeg" alt="September Project Chrono Curiosity rover prototype on flat rigid ground." width="561" height="374" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Starting with rigid ground.</strong> The early Curiosity rover provides a baseline for movement and wheel contact.</figcaption>
  </figure>
  <figure>
    <a href="/images/chrono-rover-obstacle-traversal.jpeg" target="_blank" rel="noopener noreferrer" aria-label="Open the early Curiosity rover obstacle traversal prototype">
      <img src="/images/chrono-rover-obstacle-traversal.jpeg" alt="September Project Chrono Curiosity rover prototype crossing rigid steps, with its wheels at different heights." width="566" height="377" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Crossing obstacles.</strong> Rigid steps expose how the rover’s wheels and suspension respond to uneven ground.</figcaption>
  </figure>
  <figure>
    <a href="/images/chrono-rover-deformable-terrain.jpeg" target="_blank" rel="noopener noreferrer" aria-label="Open the early Curiosity rover deformable terrain experiment">
      <img src="/images/chrono-rover-deformable-terrain.jpeg" alt="September Project Chrono Curiosity rover wheels interacting with a deformable SCM surface, with local terrain deformation visible." width="618" height="473" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Letting the ground deform.</strong> Generic SCM terrain makes wheel sinkage and local deformation part of the experiment.</figcaption>
  </figure>
</div>

## Building the framework around the physics

The November recording above uses a simple wheeled test robot. It helped make the framework’s behavior visible: driving, turning, camera capture, contact inspection, and reset. The colorful scenes below are from that earlier framework work.

<div class="project-visuals">
  <figure>
    <a href="/images/robotsim-prototype.jpg" target="_blank" rel="noopener noreferrer" aria-label="Open the earlier framework scene and robot camera screenshot">
      <img src="/images/robotsim-prototype.jpg" alt="Earlier November framework prototype with a simple wheeled robot, obstacles, and a camera inset." width="1280" height="720" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>The world and the camera.</strong> The main view and inset let me inspect the scene and the robot’s captured image.</figcaption>
  </figure>
  <figure>
    <a href="/images/robotsim-contacts.jpg" target="_blank" rel="noopener noreferrer" aria-label="Open the earlier framework physics inspection screenshot">
      <img src="/images/robotsim-contacts.jpg" alt="Earlier framework prototype showing the ground collision mesh, object outlines, contact markers, and robot camera view." width="1280" height="720" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Inspecting physical contact.</strong> Collision outlines and contact markers expose the physical model while staying out of the robot camera image.</figcaption>
  </figure>
</div>

## Where it stands now

As of **28 November 2026**, the ordinary rendering path visualizes the actual five body Husky CAD robot with Chrono driven motion and independent RGB tied to requested completed states. The Python API, CLI, and ZeroMQ foundations are in place. LAS/LAZ processing and experimental SCM terrain exist, with further validation still needed.

Gaussian environment integration is the next stage. I’ve worked through native C++ binary compatibility, Unreal build integration, and Linux/Vulkan startup to establish LCC module loading in the current Unreal installation. Functional SPZ rendering and Gaussian camera output are the next checks; the combined terrain and robot pipeline still needs validation.
