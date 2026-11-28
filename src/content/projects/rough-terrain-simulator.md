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
demoVideo: /videos/robotsim-demo.mp4
mediaCaption: 'Prototype demonstration: robot motion, camera output, and contact inspection on rigid ground. November 2026.'
tags: [C++, Python, Project Chrono, Unreal Engine, ZeroMQ, CMake]
role: Architecture design; core simulation, physics integration, environment import, Unreal visualization, Python API, and CLI.
contribution: Designed the architecture and developed the simulation core, physics integration, visualization, and control interfaces.
progress: Rigid ground prototype demonstrated with robot motion, camera output, contact inspection, and reset. Team integration is ongoing.
context: Group project · University of Oulu
---

## The project

RobotSim is a modular simulator for testing outdoor robots across terrain and obstacles. Built as a group project at the University of Oulu, it connects physical motion, camera output, and control within one simulation.

## My contribution

I designed the system architecture and worked on the core simulation framework, Chrono physics integration, terrain and environment import, Unreal Engine visualization, Python API, and command line interface.

The core controls simulation time, Chrono handles motion and contact, and Unreal renders completed simulation states. This keeps the view and robot camera tied to the same physical run while allowing experiments to be controlled through Python or the CLI.

## Demonstrated so far

The recorded prototype shows robot motion and turning, obstacle scenes, robot camera output, and live contact inspection on rigid ground. The command interface also exercises pause, stepping, and reset.

As of 20 November 2026, final robot and team component integration remain in progress. Deformable soil support is still experimental.
