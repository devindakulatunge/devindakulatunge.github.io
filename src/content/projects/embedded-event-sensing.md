---
title: Webcam Sensing for Infant Aspiration Research
shortTitle: Webcam Aspiration Research
description: Exploring whether webcam skin colour signals could inform infant aspiration research, with image processing on a Linux host and proposed embedded signal processing on an ESP32-S3.
cardDescription: Investigating skin colour signals for infant aspiration research through a proposed webcam and ESP32-S3 pipeline, with supporting pulse analysis.
category: Embedded systems
status: Research prototype · In development
year: '2026'
updated: '2026-11-28'
order: 2
image: /images/webcam-aspiration-architecture.svg
imageAlt: Proposed architecture with an RGB webcam connected by USB to a Linux host, numerical features and results exchanged with an ESP32-S3 over Wi-Fi, and local vibration for unavailable monitoring.
mediaCaption: Proposed architecture · The webcam connects to the host. Numerical signals cross Wi-Fi; processed results return to the host. Local vibration indicates unavailable monitoring.
technologyLabel: Planned technology stack
tags: [IoT, C/C++, ESP32-S3, Python, OpenCV, Linux, Signal processing, Wi-Fi]
inProgressTags: [TLS and authentication, Optional respiration analysis]
role: My responsibilities cover webcam capture and timing, feature delivery, embedded colour and pulse processing, controller interfaces, and local status logic. Integration, testing, analysis, and documentation are shared.
contribution: Webcam capture, embedded colour and pulse processing, and controller interfaces are my responsibilities in the proposed system.
progress: Architecture, processing approach, responsibilities, and evaluation are defined. Integrated operation and measured performance remain to be demonstrated; aspiration-labelled recordings are not yet confirmed.
context: Group research project · University of Oulu
---

## Why investigate this?

Can an ordinary webcam capture skin colour changes associated with infant aspiration? I’m exploring that question through a proposed pipeline that combines image processing on a Linux host with embedded signal processing on an ESP32-S3. Skin colour analysis is the main investigation; pulse estimation and optional respiration analysis provide supporting information.

During feeding, milk can enter an infant’s airway without an obvious cough, as described in [research on infant swallowing](https://doi.org/10.5535/arm.2013.37.2.175). The motivation for a camera is to investigate those signals without attaching a physiological sensor to the infant.

The hypothesis is that aspiration-related respiratory compromise may affect oxygenation or circulation and therefore optical skin signals. Such changes can be absent or have other causes. Establishing an association requires independently confirmed events.

## From skin colour to a signal

For each selected skin region, the host would record average red, green, and blue pixel intensities over time. These RGB traces turn a video into numerical signals that can be compared across analysis windows.

<div class="research-priorities">
  <div><span>Primary investigation</span><strong>Skin colour changes</strong><p>Examine colour trends and candidate features for changes that could be relevant to aspiration research.</p></div>
  <div><span>Supporting measurement</span><strong>Pulse estimation</strong><p>Look for periodic colour variation associated with blood volume changes.</p></div>
  <div><span>Optional investigation</span><strong>Respiration</strong><p>Explore breathing-related optical variation after the colour and pulse pipeline is working.</p></div>
</div>

Alongside mean-colour trends, one planned feature compares fluctuations around the pulse frequency with the average intensity in each colour channel. These are optical research observations, without a calibrated conversion to oxygen saturation. For pulse, I plan to compare a green-channel baseline with Independent Component Analysis, or ICA, which separates mixed signals. This follows an [established camera pulse method](https://doi.org/10.1364/OE.18.010762).

All three investigations share the same camera, so they can also share its artefacts.

Optional respiration would need a usable colour-based rhythm and an independent breathing reference. The [2016 method by van Gastel, Stuijk, and de Haan](https://doi.org/10.1364/BOE.7.004941) motivates that investigation; its results do not validate our feeding setup. An RGB webcam provides colour data, not nostril temperature, and a reliable breathing rhythm around the nostrils has not been established here.

## The proposed system

[View the architecture diagram at full size](/images/webcam-aspiration-architecture.svg).

The **RGB webcam connects by USB to a Linux host**, initially a laptop or Raspberry Pi. Python and OpenCV would handle capture, timestamps, skin-region tracking, RGB extraction, image-quality checks, the dashboard, and logging.

The **ESP32-S3 receives numerical signals rather than full video**. Its planned C/C++ processing covers colour features, supporting pulse estimation, signal quality, monitoring status, and local vibration control.

The proposed Wi-Fi interface carries compact signals, timestamps, and quality information to the controller, with processed measurements and status returned to the host. TLS, host-certificate verification, and authentication are planned parts of that interface.

An analysis result also needs context. In the proposed interface, I would keep the analysis window’s capture times, quality flags, and message arrival time alongside the measurement. That would make it possible to distinguish a weak optical signal from a delayed transfer, and inspect why a particular window was accepted or rejected.

## Decisions that shape the design

- **Split the image and numerical work.** Sending extracted colour signals avoids requiring the controller to acquire and process full camera frames. The host and embedded software have explicit responsibilities and a defined interface.
- **Treat camera behaviour as part of the measurement.** Lighting changes, movement, exposure adjustments, and a changing skin region can imitate physiological variation. The design records camera settings where available and checks visibility, clipping, and illumination.
- **Measure the cost of rejecting data.** Quality checks may avoid unreliable estimates while reducing the time with usable output. I plan to report accuracy together with valid-output coverage.
- **Separate update rate from response time.** The initial pulse design uses about 30 seconds of data, refreshed roughly once per second. A frequent dashboard refresh does not establish a one-second physiological response time.
- **Keep comparisons traceable.** Capture times, analysis windows, message receipt, results, and local output need timestamps. Replaying the same recordings and saved disturbances makes comparisons repeatable.

## Monitoring status is part of the design

The proposed vibration output indicates **unavailable monitoring**. It is not an established aspiration alarm. Waiting for the initial pulse window alone should not trigger it.

<figure class="monitoring-behaviour" aria-labelledby="monitoring-caption">
  <div class="monitoring-states">
    <div><span>Collecting data</span><p>Usable input is arriving, but the analysis window is still filling.</p></div>
    <div><span>Measurement available</span><p>Return a measurement with its time and quality; do not present stale estimates as current.</p></div>
    <div><span>Monitoring unavailable</span><p>The proposed rule activates local vibration after five continuous seconds of missing or unusable input.</p></div>
  </div>
  <figcaption id="monitoring-caption">Proposed status logic. After an interruption, usable input must refill a fresh analysis window before estimates resume.</figcaption>
</figure>

## My contribution

This is a group project. Within the proposed system, my focus is webcam setup, capture and frame timing, feature delivery, embedded colour-feature and pulse processing, controller interfaces, and local monitoring-status and output logic.

We share integration, testing, analysis, and documentation. The host-side region selection, image-quality assessment, dashboard, recording, and secured communication are also part of the team’s work.

## How I plan to test it

The technical comparison uses original recordings and matched versions with controlled brightness changes, occlusion, dropped frames, or interrupted transfer. Quality checks would be enabled and disabled on the same inputs and analysis windows, with separate subjects for tuning and final evaluation.

<div class="research-table-wrap">
  <table class="research-evaluation">
    <caption>Planned engineering evaluation</caption>
    <thead><tr><th scope="col">Question</th><th scope="col">Evidence to record</th></tr></thead>
    <tbody>
      <tr><th scope="row">Are the colour features stable?</th><td>Repeatability and response to recorded, controlled disturbances.</td></tr>
      <tr><th scope="row">How well does supporting pulse estimation work?</th><td>Average absolute pulse error in beats per minute, against reference finger PPG over matching intervals.</td></tr>
      <tr><th scope="row">How much usable output remains?</th><td>Valid-output coverage, with missing or rejected estimates counted as unavailable.</td></tr>
      <tr><th scope="row">Does the connected system recover?</th><td>Missing messages, communication delay, reconnection, and fresh-window collection.</td></tr>
      <tr><th scope="row">Does the status output behave correctly?</th><td>Vibration timing during sustained unusable input, with uninterrupted input and brief disturbances as controls.</td></tr>
    </tbody>
  </table>
</div>

Selected [MCD-rPPG recordings](https://github.com/ksyegorov/mcd_rppg) with synchronized reference pulse signals are planned for the pulse comparison. PPG is an optical measurement of blood volume changes. Those recordings support pulse evaluation, not infant aspiration performance. Security checks would also test rejection of an untrusted certificate and unauthorised access.

Testing the aspiration hypothesis requires skin video synchronized with independently established aspiration and comparison events. Suitable labelled recordings have **not yet been confirmed** for this project. Synthetic disturbances are tests of the processing and monitoring logic, not aspiration events.

## Current progress and next steps

The architecture, processing approach, work split, and evaluation plan are defined. Integrated operation, security behaviour, and measured performance still need demonstration.

My priorities are to implement the primary colour-analysis pipeline, connect the host and ESP32-S3, and run reproducible technical comparisons. Suitable event-labelled data are needed before testing aspiration association or whether supporting pulse adds useful information. Optional respiration comes after those foundations.

<p class="research-limitation">Research prototype. Clinical aspiration detection performance has not been established.</p>
