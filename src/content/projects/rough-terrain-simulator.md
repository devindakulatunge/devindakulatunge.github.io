---
title: 'RobotSim: Rough Terrain Simulator'
shortTitle: 'RobotSim: rough terrain simulator'
description: A University of Oulu group project combining Project Chrono physics, Unreal Engine visualization, and Python control for outdoor robot simulation.
category: Robotics
status: Working prototype
year: '2026'
order: 1
image: /images/robotsim-prototype.jpg
imageAlt: RobotSim prototype showing a wheeled test robot, terrain and obstacles in Unreal Engine, with the robot camera view at the top right.
video: /videos/robotsim-demo.mp4
demoVideo: /videos/robotsim-demo.mp4
mediaCaption: 'Prototype demonstration: robot motion, camera output, and contact inspection on rigid ground. November 2026.'
tags: [C++, Python, Project Chrono, Unreal Engine, ZeroMQ, CMake]
role: Architecture design; core simulation, physics integration, environment import, Unreal visualization, Python API, and CLI.
contribution: Designed the architecture and developed the simulation core, physics integration, visualization, and control interfaces.
progress: Rigid ground prototype demonstrated with robot motion, camera output, contact inspection, and reset. Team integration is ongoing.
context: Group project · University of Oulu
---

## Why we’re building it

We’re building RobotSim to test outdoor robots in a simulated world before taking them into the field. The goal is to bring terrain, robot motion, sensing, and control together so we can run useful, repeatable experiments.

This is a group project at the University of Oulu. I designed the system architecture and worked on the foundation that connects the physics, environment, visualization, and user interfaces.

## The architecture I designed

The important decision was to give the simulator one clock and one physical world. The C++ core manages time, commands, and the life of a simulation run. Project Chrono calculates the robot’s movement and contact with the ground. Unreal Engine takes the completed positions and draws the scene.

This gives each part a clear job. Changing how the scene looks can leave the underlying physics intact, while a Python script can control the same simulation that a person is watching.

<figure class="simulation-architecture" aria-labelledby="architecture-caption">
  <div class="architecture-track">
    <div class="architecture-node">
      <span class="architecture-label">Control</span>
      <strong>Python API + CLI</strong>
      <p>Load a scene, drive, pause, step, and reset.</p>
    </div>
    <div class="architecture-arrow" aria-hidden="true">→</div>
    <div class="architecture-node architecture-runtime">
      <span class="architecture-label">Core + physics</span>
      <div class="architecture-pair">
        <div><strong>C++ core</strong><p>Clock, commands, and run state.</p></div>
        <div><strong>Project Chrono</strong><p>Robot motion and terrain contact.</p></div>
      </div>
    </div>
    <div class="architecture-arrow" aria-hidden="true">→</div>
    <div class="architecture-node">
      <span class="architecture-label">View + robot camera</span>
      <strong>Unreal Engine</strong>
      <p>Renders completed simulation states.</p>
    </div>
  </div>
  <figcaption id="architecture-caption">Commands enter through the API. Completed physical states go to Unreal. Camera images return to the core with the state and time they belong to.</figcaption>
</figure>

Camera capture needs that same care. If rendering takes longer than a physics step, the returned image still needs to match the moment it was requested for. I worked on keeping that connection intact while Unreal captures an image and sends it back, including rejecting images left over from a previous run after a reset.

## What I worked on

My work covers six components:

- **Simulation core:** the clock, starting and stopping a run, and handling pause, step, reset, and shutdown.
- **Physics integration:** connecting Project Chrono to the framework so robot motion and ground contact come from the physics engine.
- **Environment import:** preparing terrain and object data, including units and origins, so the physical world and its visual representation line up.
- **Unreal visualization:** displaying robot movement, returning robot camera images, and making contact data visible for inspection.
- **Python API:** letting scripts configure and control a run, request images, and inspect the simulation.
- **Command line interface:** making those operations available directly from the terminal for testing and demonstrations.

I also investigated compatibility problems where the team’s components meet, including contact materials, robot body names, model alignment, and build compatibility. That work helps identify what needs to change before the components can be tested together.

## A closer look at the demo

The bright terrain and simple wheeled robot are part of a test scene. At this stage, they make it easier to see what the framework is doing: how the robot moves, what it touches, and whether the camera follows the correct state.

<div class="project-visuals">
  <figure>
    <a href="/images/robotsim-prototype.jpg" target="_blank" rel="noopener noreferrer" aria-label="Open the simulator scene and robot camera screenshot at full size">
      <img src="/images/robotsim-prototype.jpg" alt="A wheeled test robot beside an obstacle and barrier, with its camera image shown in the upper right." width="1280" height="720" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>The scene and the robot’s view.</strong> The main window shows the test world. The inset shows the image captured by the robot camera.</figcaption>
  </figure>
  <figure>
    <a href="/images/robotsim-contacts.jpg" target="_blank" rel="noopener noreferrer" aria-label="Open the physics and contact inspection screenshot at full size">
      <img src="/images/robotsim-contacts.jpg" alt="RobotSim with the ground collision mesh, object outlines, and contact markers visible while the robot camera continues to show the scene." width="1280" height="720" loading="lazy" decoding="async" />
    </a>
    <figcaption><strong>Looking underneath the graphics.</strong> Collision outlines and contact markers expose the physical model used by Chrono. These inspection overlays stay out of the robot camera image.</figcaption>
  </figure>
</div>

The recording shows driving and turning, camera output, contact inspection, and the command workflow. Pause, stepping, and reset let me stop at a known state, look at the result, and start another run.

## What works today

The demonstrated prototype runs on rigid ground with Chrono physics, an Unreal view, robot camera output, and control through the API and CLI. Checks cover the physics integration, Python interfaces, camera capture, and reset behavior.

This page reflects work through **20 November 2026**. Testing with the final robot model and bringing the team’s remaining components together are ongoing. Soil that deforms under the wheels is a separate experimental extension; the video shows the rigid ground prototype.
