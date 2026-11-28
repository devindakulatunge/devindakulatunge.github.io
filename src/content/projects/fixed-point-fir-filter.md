---
title: Fixed-Point FIR Filter Design and Precision Budgeting
shortTitle: Fixed-Point FIR Filters
description: Designing a 30 kHz high-pass FIR filter, choosing coefficient and accumulator formats, and measuring how rounding and clipping change the output in MATLAB.
cardDescription: A high-pass filter study connecting frequency-response requirements to coefficient storage, overflow bounds, and measured rounding error.
category: Signal processing
status: Completed · MATLAB study
year: '2026'
order: 6
image: /images/project-snapshots/fir-filter-designer.png
imageIsSnapshot: true
imageWidth: 1600
imageHeight: 900
previewLabel: Original tool screenshot
imageAlt: Original MATLAB Filter Designer screenshot showing the initial high-pass design, a 30 kHz sample rate, 4.5 and 5.6 kHz band edges, and 0.5 dB and 60 dB targets.
mediaCaption: Original Filter Designer screenshot · Initial floating-point design. The selected 73-tap, 14-bit result is evaluated below.
tags: [MATLAB, FIR filters, Fixed point, Signal Processing Toolbox, Fixed-Point Designer]
role: Designed and compared equiripple filters, searched coefficient formats, bounded accumulator growth, and analysed rounding with the supplied FIR simulator.
contribution: Designed the filters and precision sweeps, checked overflow bounds, and compared response quality with coefficient storage.
progress: Filter design, saved response measurements, and rounding-error experiments are complete. This is a numerical study, not a hardware implementation.
context: Signal Processing Systems · Group 22 · University of Oulu
---

## A filter has to survive quantization

A floating-point design can meet its frequency requirements and still fail once its coefficients are stored with fewer bits. I studied that gap using a high-pass FIR filter, which combines a finite set of weighted input samples.

At a 30 kHz sample rate, the design must suppress frequencies below 4.5 kHz and pass frequencies above 5.6 kHz. The limits are 0.5 dB passband ripple and at least 60 dB stopband attenuation. Ripple describes variation in the passed signal; attenuation describes how strongly unwanted frequencies are suppressed.

## A longer filter with a smaller storage budget

The initial equiripple design used 65 taps and needed 17 coefficient bits to retain the required response after quantization. I then tightened the floating-point design targets, creating a 73-tap filter with more response margin.

That longer filter passed the original requirements with **14-bit coefficients**. Counting every tap, storage fell from 1,105 to 1,022 bits, a **7.51% reduction**. The selected quantized response has 0.326 dB ripple and 62.700 dB attenuation. This saves coefficient storage; it does not establish a reduction in computation or measured hardware power.

I used the original response limits as the common acceptance test for both designs. After quantizing the actual coefficients, I recalculated the response and checked the passband, stopband, and exact band edges again. This kept the storage comparison tied to two filters that meet the same requirements, rather than comparing word lengths in isolation.

<figure class="project-evidence">
  <a href="/images/project-snapshots/fir-passband.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/fir-passband.png" alt="Original MATLAB passband plot comparing the selected floating-point prototype with its signed fourteen-bit coefficient response." width="3076" height="1713" loading="lazy" />
  </a>
  <figcaption>Original passband figure from the selected 73-tap design. The quantized coefficients give 0.326 dB ripple, within the original 0.5 dB limit.</figcaption>
</figure>

<figure class="project-evidence">
  <a href="/images/project-snapshots/fir-stopband.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/fir-stopband.png" alt="Original MATLAB stopband plot comparing the floating-point and fourteen-bit coefficient responses below the minus sixty dB requirement." width="3102" height="1713" loading="lazy" />
  </a>
  <figcaption>Original stopband figure. The selected quantized design gives 62.700 dB attenuation and is checked at the exact band edge.</figcaption>
</figure>

## Giving the accumulator enough room

I used the sum of absolute coefficient values to bound the output and every partial sum for inputs with magnitude at most one. The quantized coefficients give a bound of 2.290039, which needs one accumulator guard bit.

For the 11-bit output, I kept eight fractional bits to cover that bound. Nine fractional bits happened to work better on the recorded random input, but their smaller range cannot accommodate every allowed input sequence. That distinction matters: the best result on one recording is not a general range guarantee.

## Measuring the cost of fewer bits

Using the unchanged course FIR simulator, I compared sine and random inputs, then varied output fraction length and product-register precision. More fractional bits initially reduce rounding error. Beyond nine on the random record, lost range causes clipping and the error rises sharply.

I also tested how far the product register could be shortened under a chosen 0.5 dB error-power allowance. Removing nine bits leaves a **16-bit product register** and raises recorded error power by 0.196 dB. Removing ten raises it by 0.536 dB, exceeding that allowance.

<figure class="project-evidence">
  <a href="/images/project-snapshots/fir-product-precision.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/fir-product-precision.png" alt="Original MATLAB product-register sweep showing error power across the full range and an enlarged view near the half dB allowance." width="4430" height="2151" loading="lazy" />
  </a>
  <figcaption>Original product-register experiment on the saved 256-sample random record. Removing nine bits leaves a 16-bit register and raises error power by 0.196 dB; removing ten exceeds the 0.5 dB allowance.</figcaption>
</figure>

## Evidence and limits

I combined response measurements, explicit range bounds, and saved simulation records rather than relying on a single error figure. The scripts use MATLAB, Signal Processing Toolbox, and Fixed-Point Designer; the FIR simulation helpers were supplied by the course.

The [coefficient search](/data/dsp/fir-coefficient-search.csv), [output-precision sweep](/data/dsp/fir-output-precision.csv), and [product-register sweep](/data/dsp/fir-product-precision.csv) retain the numerical comparisons. The rounding results describe the recorded inputs and selected arithmetic settings.
