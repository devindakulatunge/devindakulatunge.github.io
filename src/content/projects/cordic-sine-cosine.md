---
title: CORDIC Rotations and Sine/Cosine Generation
shortTitle: CORDIC Rotations
description: Modelling rotations with shifts and additions, selecting fixed-point formats for sine and cosine, and investigating a case where an extra iteration makes the answer worse.
cardDescription: A fixed-point CORDIC study linking iteration count, angle precision, and output error, with an integer model checked against the course simulator.
category: Signal processing
status: Completed · MATLAB study
year: '2026'
order: 7
image: /images/dsp/cordic-architecture.svg
bannerImage: /images/dsp/cordic-banner.svg
imageAlt: Recorded CORDIC sine and cosine samples around the unit circle, with eleven iterations, thirteen-bit coordinates, and twelve-bit angles meeting the 0.001 error requirement at eight specified phases.
mediaCaption: Numerical design illustration using the recorded eight CORDIC outputs · Accuracy is specific to these phases and arithmetic settings.
tags: [MATLAB, CORDIC, Fixed point, Numerical modelling, Fixed-Point Designer]
role: Developed rotation calculations, a stored-integer model and parameter search, adapted the supplied CORDIC driver, and investigated boundary failures.
contribution: Modelled the arithmetic, searched word lengths and iteration counts, and traced an unexpected error increase to a quantized angle decision.
progress: The rotation study, parameter search, and eight-phase sine/cosine checks are complete. No physical datapath performance is claimed.
context: Signal Processing Systems · Group 22 · University of Oulu
---

## Rotations without a general multiplier

CORDIC builds a rotation from a sequence of smaller rotations using shifts and additions. That makes the relationship between arithmetic precision and control decisions visible: each step chooses a direction from the angle still left to rotate.

I used MATLAB to study a vector rotation, an eight-sample sine/cosine generator, and a fixed-angle rotator for a discrete cosine transform. My work included the calculations, parameter search, and an integer arithmetic model, with the supplied CORDIC simulator used for comparison.

## Choosing precision and iteration count together

The sine/cosine generator starts at 21° and advances by 45° for eight samples. I mapped the angles into range, applied a quadrant initialization, then reused a sequential CORDIC model. The initial phase calculations use double precision; this study does not include a quantized phase accumulator.

I searched **12,696 combinations** of coordinate precision, angle precision, and iteration count. Acceptance required every sine and cosine error to remain strictly below 0.001, with no internal overflow.

For these phases, the selected configuration uses **13-bit coordinates, 12-bit angles, and 11 iterations**. Its largest absolute output error is 0.000974924. The integer model was checked against the unchanged course simulator, keeping its rounding and wraparound behaviour explicit.

The stored-integer model gave me visibility into each step: the residual angle, rotation direction, coordinate values, and any overflow. When a neighbouring configuration failed, I could inspect where its decisions or values diverged, rather than only comparing the final sine or cosine. This helped connect the parameter search to a specific arithmetic cause.

<figure class="project-evidence">
  <a href="/images/dsp/cordic-errors.svg" aria-label="Open the eight-phase CORDIC output errors at full size">
    <img src="/images/dsp/cordic-errors.svg" alt="Recorded absolute cosine and sine errors at phases 21 through 336 degrees. All sixteen errors are below 0.001; the maximum is approximately 0.000974924." width="1000" height="580" loading="lazy" />
  </a>
  <figcaption>All eight specified phases, compared with double-precision sine and cosine at the original angles. Lines connect discrete test points as a visual guide.</figcaption>
</figure>

## Why one more iteration failed

Eleven iterations pass. Twelve fail at the same word lengths. I traced this to the stored residual angle at 156° and 336°: it had rounded to zero, although the residual calculated with unquantized angles was negative.

The direction rule treats zero as positive. The extra step therefore turns the wrong way and raises the largest error to 0.001463206. Increasing the iteration count helps only when the angle representation still supports the required decision.

<figure class="project-evidence">
  <a href="/images/dsp/cordic-boundaries.svg" aria-label="Open the neighbouring CORDIC configurations at full size">
    <img src="/images/dsp/cordic-boundaries.svg" alt="The selected configuration passes, while one fewer coordinate bit, one fewer angle bit, ten iterations, and twelve iterations all exceed the 0.001 error threshold." width="1000" height="580" loading="lazy" />
  </a>
  <figcaption>Recorded boundary checks against the same strict output-error requirement. Each row changes one setting from the selected configuration.</figcaption>
</figure>

## Checking the rotation itself

For a 159.9° vector rotation, a 90° initialization brings the remaining angle into the basic CORDIC range. Six smaller rotations leave a residual magnitude of about 0.1201°, within the 0.2° requirement. I tracked the gain separately so that angle error and coordinate scaling were not confused.

I also searched a three-valued sequence, allowing a rotation to be skipped. For the −11.25° transform rotator, three active rotations give a residual of about 0.05993°, with the resulting gain recorded for compensation.

The [eight output samples](/data/dsp/cordic-samples.csv) and [boundary configurations](/data/dsp/cordic-boundaries.csv) contain the recorded measurements. These findings apply to the stated phases, search grid, and rounding rules; they are not hardware timing or power measurements.
