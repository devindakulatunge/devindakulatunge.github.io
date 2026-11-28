---
title: Digital Design & Verification
shortTitle: Digital design & verification
description: Digital design coursework exploring simulation, timing constraints, gate level behavior, and verification coverage.
category: Digital design
status: Coursework
year: '2026'
order: 9
image: /images/digital-verification.svg
imageAlt: Illustrative digital waveform with clock, RTL, and gate level signals beside a simplified logic diagram.
tags: [RTL simulation, Timing analysis, Gate level simulation, Verification]
role: Design implementation, simulation, and analysis through laboratory exercises and project work.
contribution: Design implementation, simulation, and timing analysis.
progress: Laboratory and project work covering RTL, gate level simulation, timing constraints, and verification coverage.
context: Digital techniques coursework · University of Oulu
---

## From a design to its behavior

Digital design becomes more concrete when a functional model is compared with an implementation that includes gate delays. This coursework connects RTL simulation, timing constraints, gate level simulation, and verification.

## What the work covers

- Running and comparing RTL and gate level simulations.
- Applying clock constraints and inspecting timing reports.
- Using delay annotation to study implementation behavior.
- Checking how input timing affects observed waveforms.
- Examining assertion, branch, statement, and toggle coverage.

## Reading timing alongside function

An RTL waveform shows how the logic behaves under its simulation model. Gate level simulation adds implementation delays, so I also look at when a value becomes stable relative to the clock and input stimulus. Timing reports and annotated waveforms provide two views of that question: whether a path meets its constraint, and how the signals change over time.

## Using coverage to guide inspection

Coverage shows which parts of the design and its checks were exercised. I read branch, statement, toggle, and assertion coverage alongside the stimulus and expected behaviour. Unexercised cases identify areas to inspect; a covered statement or transition still needs a meaningful check of the result. The aim is to understand what the tests establish and where their evidence stops.

## The connection to my background

At Synopsys Inc, I worked on power estimation and signoff validation for PrimePower. These laboratory exercises build on my interest in relating tool output to the behavior of the underlying design.

## What I focus on

I am interested in what a result actually demonstrates: the assumptions behind a simulation, what timing information has been included, and which behaviors have been exercised by a test.

The waveform above is illustrative. It is not an exported simulation trace or a claim about a particular design’s timing.
