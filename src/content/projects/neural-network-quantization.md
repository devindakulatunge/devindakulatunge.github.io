---
title: Fixed-Point Quantization for a Neural Network
shortTitle: Neural Network Quantization
description: Investigating how weight precision, accumulator range, and input/output word length affect a neural network, using MATLAB models and separate calibration and test data.
cardDescription: Finding a workable precision budget for a small neural network by tracing clipping, checking output error, and comparing fixed-point formats.
category: Signal processing
status: Completed · MATLAB study
year: '2026'
order: 5
image: /images/project-snapshots/quantization-standard-deviation.png
imageIsSnapshot: true
imageWidth: 3408
imageHeight: 1509
previewLabel: Original MATLAB results
imageAlt: Original MATLAB precision sweep and enlarged seven- and eight-bit comparison against the 2.85 output-error threshold.
mediaCaption: Original MATLAB result · Sample standard deviation over 600 scalar test-output errors, with an enlarged view near the acceptance threshold.
tags: [MATLAB, Fixed point, Quantization, Neural networks, Numerical testing]
role: Implemented the weight-quantization function, investigated accumulator clipping, and compared precision settings against a floating-point reference.
contribution: Implemented and checked quantization, investigated clipping, and selected a precision budget from recorded error measurements.
progress: The MATLAB study and recorded precision sweeps are complete. Results apply to the supplied network, data, and arithmetic settings.
context: Signal Processing Systems · Group 22 · University of Oulu
---

## How many bits are enough?

A smaller number format can reduce the bits a system needs to store and process. It also changes the calculation. I wanted to see where those changes became unacceptable, rather than choosing a word length from the final output alone.

For this course project, I studied a supplied **300 → 10 → 3** network in MATLAB. The setup uses generated data, with 200 samples for calibration and a separate 200 for testing. This is an investigation of numerical error, rather than recognition accuracy on a real-world dataset.

## Fixing range before chasing precision

I implemented the weight-quantization function: map each weight to an unsigned integer, round it, clip it to the allowed range, then reconstruct its numerical value. Scale and zero point determine how the integer codes represent positive and negative weights.

The starting configuration used four-bit weights and one guard bit. Guard bits give the accumulator, where products are added together, more room. With only one, both layers clipped values before the output was produced.

I compared guard-bit settings while keeping the four-bit weights and two shift-add terms unchanged. Four guard bits were the smallest tested setting that removed accumulator clipping across both datasets and the full 4–8-bit input/output sweep. That establishes a result for these data, not an overflow guarantee for arbitrary inputs.

Rounding changes the represented weights; saturation replaces an out-of-range sum with a limit. Those effects need different fixes. I checked the accumulator first so that the input/output precision sweep would not hide a range problem inside the network. That kept the reason for each parameter change visible.

<figure class="project-evidence">
  <a href="/images/project-snapshots/quantization-baseline-warning.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/quantization-baseline-warning.png" alt="Original output showing accumulator saturation in both layers during calibration and testing with four-bit input/output, four-bit weights and one guard bit." width="1269" height="308" loading="lazy" />
  </a>
  <figcaption>Original baseline output. With four-bit input/output and one guard bit, both layers report accumulator saturation. The guard-bit sweep below records the wider comparison.</figcaption>
</figure>

## Choosing the input/output width

With the clipping issue addressed, I compared the quantized and floating-point outputs. Both paths receive the same quantized input, keeping this comparison focused on the network arithmetic.

The requirement was a sample standard deviation of output error below 2.85. Seven input/output bits gave 2.9814; eight gave **2.8136**, passing with a small margin. Additional checks at two and three bits also failed, making eight the smallest passing width among the tested 2–8-bit settings.

<figure class="project-evidence">
  <a href="/images/project-snapshots/quantization-output-comparison.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/quantization-output-comparison.png" alt="Original MATLAB scatter plots comparing fixed-point and floating-point outputs at four through eight input/output bits, with mean error and standard deviation for each." width="2949" height="3919" loading="lazy" />
  </a>
  <figcaption>Original output-comparison figure. Each panel contains the same 600 scalar test outputs at one input/output width. The equality line and error bands show both spread and offset.</figcaption>
</figure>

## Checking what the result actually means

I checked the quantizer against the supplied reference and edge cases, audited clipping separately, and retained the generated data and parameters for repeatable comparisons.

Standard deviation does not include mean offset. The eight-bit case still has a mean error of about +0.9476, so passing the specified threshold does not mean the two outputs are identical. The study establishes a precision choice for this model; it does not measure hardware area, power, or application accuracy.

The [precision sweep](/data/dsp/quantization-precision.csv) and [guard-bit sweep](/data/dsp/quantization-guards.csv) contain the recorded results. My separate [digit-recognition project](/work/digit-recognition-processor/) applies reduced-precision arithmetic to a trained classifier.
