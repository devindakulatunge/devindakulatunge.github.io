---
title: Fixed-Point FIR Filter Design and Precision Budgeting
shortTitle: Fixed-Point FIR Filters
description: Designing a 30 kHz high-pass FIR filter, choosing coefficient and accumulator formats, and measuring how rounding and clipping change the output in MATLAB.
cardDescription: A high-pass filter study connecting frequency-response requirements to coefficient storage, overflow bounds, and measured rounding error.
category: Signal processing
status: Completed · MATLAB study
year: '2026'
order: 6
image: /images/dsp/fir-architecture.svg
bannerImage: /images/dsp/fir-banner.svg
imageAlt: A high-pass filter response with a 30 kHz sample rate and a selected 73-tap, 14-bit coefficient design, saving 7.51 percent of coefficient storage against the compared baseline.
mediaCaption: Design illustration from the saved filter coefficients · Storage comparison counts every tap and excludes symmetry reduction.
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
  <a href="/images/dsp/fir-response.svg" aria-label="Open the selected FIR frequency response at full size">
    <img src="/images/dsp/fir-response.svg" alt="Frequency response calculated from the saved floating-point and 14-bit coefficient arrays, showing a high-pass response and an enlarged passband within the original ripple requirement." width="1000" height="760" loading="lazy" />
  </a>
  <figcaption>Response recalculated from the saved coefficients. The quantized filter is checked against the original 0.5 dB and 60 dB requirements, including the band edges.</figcaption>
</figure>

## Giving the accumulator enough room

I used the sum of absolute coefficient values to bound the output and every partial sum for inputs with magnitude at most one. The quantized coefficients give a bound of 2.290039, which needs one accumulator guard bit.

For the 11-bit output, I kept eight fractional bits to cover that bound. Nine fractional bits happened to work better on the recorded random input, but their smaller range cannot accommodate every allowed input sequence. That distinction matters: the best result on one recording is not a general range guarantee.

## Measuring the cost of fewer bits

Using the unchanged course FIR simulator, I compared sine and random inputs, then varied output fraction length and product-register precision. More fractional bits initially reduce rounding error. Beyond nine on the random record, lost range causes clipping and the error rises sharply.

I also tested how far the product register could be shortened under a chosen 0.5 dB error-power allowance. Removing nine bits leaves a **16-bit product register** and raises recorded error power by 0.196 dB. Removing ten raises it by 0.536 dB, exceeding that allowance.

<figure class="project-evidence">
  <a href="/images/dsp/fir-precision.svg" aria-label="Open the FIR precision experiments at full size">
    <img src="/images/dsp/fir-precision.svg" alt="Recorded output error improves through nine fractional bits, then worsens with clipping. A second plot shows nine removed product bits within the 0.5 dB allowance and ten just outside it." width="1000" height="600" loading="lazy" />
  </a>
  <figcaption>Both sweeps use the same 256-sample random record. The product-register plot enlarges the decision boundary; the downloadable data include the complete sweep.</figcaption>
</figure>

## Evidence and limits

I combined response measurements, explicit range bounds, and saved simulation records rather than relying on a single error figure. The scripts use MATLAB, Signal Processing Toolbox, and Fixed-Point Designer; the FIR simulation helpers were supplied by the course.

The [coefficient search](/data/dsp/fir-coefficient-search.csv), [output-precision sweep](/data/dsp/fir-output-precision.csv), and [product-register sweep](/data/dsp/fir-product-precision.csv) retain the numerical comparisons. The rounding results describe the recorded inputs and selected arithmetic settings.
