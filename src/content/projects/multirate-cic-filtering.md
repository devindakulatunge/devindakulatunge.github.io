---
title: Multirate FIR Filtering and CIC Decimation
shortTitle: Multirate & CIC Filtering
description: Moving filter computation to lower sample rates, checking alias and image suppression, and sizing a fixed-point CIC decimator whose internal registers are allowed to wrap.
cardDescription: A multirate filter design with a calculated 96.1% MAC reduction, backed by response checks and a separate fixed-point CIC study.
category: Signal processing
status: Completed · MATLAB study
year: '2026'
order: 8
image: /images/project-snapshots/multirate-response.png
imageIsSnapshot: true
imageWidth: 2604
imageHeight: 2137
previewLabel: Original MATLAB results
imageAlt: Original MATLAB overall-response and enlarged passband plots comparing the multirate cascade, single-rate reference and harmonic bounds.
mediaCaption: Original MATLAB result · Overall response and conservative harmonic bounds. Computation savings are calculated operation counts.
tags: [MATLAB, Multirate DSP, Polyphase filters, CIC filters, Fixed point]
role: Compared rate-conversion structures, designed the multirate cascade, checked harmonic response bounds, and tested CIC word length against an equivalent FIR.
contribution: Selected the rate changes and filter parameters, checked the complete response, and verified fixed-point CIC behaviour at input limits.
progress: The MATLAB design, response analysis, and CIC simulation checks are complete. Computational savings are calculated operation counts.
context: Signal Processing Systems · Group 22 · University of Oulu
---

## Do the expensive work at a lower rate

A narrow transition band can make a single-rate FIR filter long and expensive to evaluate. I explored a different arrangement: reduce the sample rate in stages, filter at the lower rate, then restore the original output rate.

The main design starts and ends at 120 kHz, passing frequencies up to 2.4 kHz and suppressing frequencies from 3.2 kHz. Its limits are 0.15 dB ripple and 70 dB attenuation. I compared decimation factors and chose **4 × 3**, producing the rate sequence **120 → 30 → 10 → 30 → 120 kHz**.

## Compare complete designs, not just tap counts

The selected cascade uses 19- and 27-tap outer filters and a 46-tap kernel at 10 kHz. Counting the arithmetic at each stage gives **2.14 million multiply-accumulate operations per second**, compared with 54.72 million for the passing 456-tap single-rate reference.

That is a calculated **96.1% reduction in MAC count**. The comparison excludes coefficient-symmetry savings, separate interpolation scaling, and control overhead. It does not establish a hardware speedup or a power reduction.

The lower-rate kernel still needs supporting filters. The outer stages protect the retained signal before samples are discarded and suppress unwanted images as the rate is restored. I included their arithmetic in the cost model, so the saving accounts for the complete filter chain rather than just the smallest processing stage.

## Checking what rate changes can hide

An impulse response at one alignment does not describe every output of this multirate system. Downsampling can fold unwanted frequencies into the retained band, while upsampling can create images.

I checked all twelve output harmonics and bounded their combined contribution, then compared the harmonic calculation with time-domain tone tests. The completed cascade passes even though individual filters miss some of their tighter design targets. I checked the assembled response rather than treating the design-tool inputs as achieved performance.

A separate rational-converter study moved computation around a 5/3 rate change using polyphase branches. Its efficient schedule matched the reference output and reduced the calculated work from 5.16 billion to 344 million MAC/s by avoiding operations on inserted zeros and discarded samples.

<figure class="project-evidence">
  <a href="/images/project-snapshots/multirate-polyphase.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/multirate-polyphase.png" alt="Original project diagram of a five-over-three rational converter with three polyphase branches." width="2406" height="742" loading="lazy" />
  </a>
  <figcaption>Original rational-converter study diagram. This separate 5/3 example uses a 43 MHz input and an internal 215 MHz upsampled rate; it is distinct from the 120 kHz filter cascade above.</figcaption>
</figure>

## When overflow is part of the design

The second part studies a five-stage CIC decimator, built from integrators and delayed differences rather than general multipliers. I used the supplied simulator and checked it against its equivalent full-precision FIR.

With a decimation factor of four, the unnormalised gain is 1,024. A 10-bit input with eight fractional bits therefore needs **20-bit registers** to cover the allowed input range without discarding fractional precision.

The integrators can wrap internally under matching two’s-complement modular arithmetic. The later differences still recover the correct bounded result. Saturating those internal sums would break that cancellation.

<figure class="project-evidence">
  <a href="/images/project-snapshots/cic-stages.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/cic-stages.png" alt="Original MATLAB traces for all five integrator and comb stages, showing internal wrapping and a final output settling to 1024 for unit input." width="2252" height="2674" loading="lazy" />
  </a>
  <figcaption>Original unit-input simulation with 500 input samples. Internal integrator wrapping is visible while the final comb output settles to 1,024. Separate limit tests are retained in the linked test data.</figcaption>
</figure>

## Test the boundary, including a failing choice

I checked unit input and both input limits. The 20-bit implementation matches the reference in all three recordings despite repeated internal wraps. Reducing the registers to 19 bits fails the two limit tests, making the word-length decision visible rather than relying only on the nominal case.

The [CIC test results](/data/dsp/cic-tests.csv) and [multirate comparison](/data/dsp/multirate-summary.csv) retain the numerical evidence. This work uses MATLAB and supplied course utilities; the filter design, response analysis, scheduling comparison, and range checks are my focus.
