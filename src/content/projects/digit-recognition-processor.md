---
title: Handwritten Digit Recognition on a Custom Processor Model
shortTitle: Digit Recognition on a Custom Processor
description: Training a compact digit-recognition network in Python and NumPy, implementing C inference, and comparing fixed-point, Float16, scalar, and SIMD execution on a TTA processor model.
cardDescription: A trained digit recogniser running as C matrix operations on a custom processor model, with separate checks for recognition accuracy, arithmetic correctness, and simulator cost.
category: Computer architecture
status: Implemented · Simulator tested
year: '2026'
updated: '2026-11-25'
order: 4
image: /images/project-snapshots/digit-training.png
imageIsSnapshot: true
imageWidth: 2005
imageHeight: 707
previewLabel: Original training results
imageAlt: Original training and validation curves showing cross-entropy loss and accuracy, with the selected epoch marked.
mediaCaption: Original training run · Loss and accuracy on the training and validation splits; the test set was reserved for final evaluation.
tags: [C, Python, NumPy, TCE / OpenASIP, Neural networks, SIMD, Mixed precision, Linux]
role: Network training and parameter export, C inference, integration with the existing processor model, independent numerical checks, and performance evaluation.
contribution: Trained the network, implemented and tested C inference, and compared four arithmetic profiles on the same processor model.
progress: Host training, full-test evaluation, target-cohort checks, and simulator benchmarks are complete. A clean VM rebuild reproduced the recorded target results.
context: Individual course project · Application Specific Signal Processors · University of Oulu
---

## From a matrix library to a working network

This project puts my [matrix-processing work](/work/simd-matrix-processor/) into a complete application. I trained a small neural network to recognise handwritten digits, exported its parameters, and implemented inference in C on the same TTA processor model.

Each input is an 8 × 8 image represented by 64 pixel counts. The network has layers of **64 → 32 → 16 → 10**, with ReLU after the two hidden layers. ReLU keeps positive values and replaces negative values with zero. Three matrix products lead to ten output scores, with the highest score selecting the digit.

<figure class="project-evidence">
  <a href="/images/project-snapshots/digit-examples.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/digit-examples.png" alt="Ten original eight-by-eight handwritten-digit examples labelled with their true and predicted classes." width="2005" height="889" loading="lazy" />
  </a>
  <figcaption>Original project sample figure, with one correctly classified example per digit. These illustrative examples do not replace full-test-set evaluation. Pixel data: Alpaydin and Kaynak, <a href="https://doi.org/10.24432/C50P49">UCI Optical Recognition of Handwritten Digits</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</figcaption>
</figure>

## Keeping training and evaluation separate

I used the [UCI Optical Recognition of Handwritten Digits dataset](https://doi.org/10.24432/C50P49), which provides separate training and test files. From the training file, 3,446 images were used for optimisation and 377 for validation. The 1,797 test images were reserved for final evaluation.

Training used Python and NumPy, with backpropagation and gradient checks. Validation loss selected the exported model. A separate retraining run, with no test file available, reproduced the same split and parameters.

## Keeping inference comparable

All four profiles use the same model and processor: fixed point or Float16 matrix arithmetic, each with scalar or two-lane SIMD execution. Bias addition and activations remain Float32, so this is **mixed-precision inference**.

I reused the matrix library without changing its numerical rules. The C interface exposes both hidden layers and output scores, allowing intermediate results to be checked rather than looking only at the final digit.

I kept training and inference as separate interfaces. Training produces a fixed set of parameters; the C implementation consumes the exported values. Checking hidden-layer values as well as final scores helps locate whether a discrepancy starts in input normalisation, one matrix product, or the final class selection. A correct label alone could hide a numerical disagreement earlier in the network.

One integration probe found that the old byte-to-Float32 conversion path changed odd pixel counts. I replaced that path with an exact lookup for the 17 possible input levels and checked the entire input domain.

## Testing the model and its implementation

<div class="project-results" role="region" aria-label="Digit recognition accuracy results" tabindex="0">
  <table>
    <caption>Recorded accuracy in all four profiles</caption>
    <thead><tr><th scope="col">Evaluation</th><th scope="col">Images</th><th scope="col">Correct</th><th scope="col">Accuracy</th></tr></thead>
    <tbody>
      <tr><th scope="row">Full host test set</th><td>1,797</td><td>1,709</td><td>95.10%</td></tr>
      <tr><th scope="row">Separate TTA cohort</th><td>100</td><td>97</td><td>97%</td></tr>
    </tbody>
  </table>
</div>

The target cohort contains ten predetermined images per digit, selected without checking predictions. Its 97% result describes that smaller cohort. Full-test-set accuracy was measured on the host.

Arithmetic correctness is a separate question. All 400 target inferences matched independent expected values for 23,200 hidden-layer and output words. Guards, allocation failures, and unchanged output on failure were also checked. A clean VM extraction reproduced the target results and timed runs.

<figure class="project-evidence">
  <a href="/images/project-snapshots/digit-confusion.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/digit-confusion.png" alt="Original confusion matrix showing the true and predicted digit classes across all 1797 host test images." width="1058" height="905" loading="lazy" />
  </a>
  <figcaption>Original full-test-set confusion matrix. The diagonal contains correct predictions; the other cells show which digits were confused. There were 1,709 correct predictions from 1,797 images.</figcaption>
</figure>

All four profiles produced the same predicted labels as the wider reference on the full host test set. The remaining classification errors therefore belong to the model on those images rather than a disagreement introduced by the selected arithmetic profiles.

## Measuring the complete prediction

<figure class="project-evidence">
  <a href="/images/project-snapshots/digit-cycles.png" aria-label="Open the original project figure at full size">
    <img src="/images/project-snapshots/digit-cycles.png" alt="Original benchmark plot of mean full-inference simulator cycles for scalar and SIMD Float16 and fixed-point arithmetic." width="1785" height="707" loading="lazy" />
  </a>
  <figcaption>Original project benchmark figure. Mean complete-inference cycles over ten images per profile, using the same processor model and compiler settings.</figcaption>
</figure>

SIMD gives a **1.150× Float16 speedup** and **1.029× fixed-point speedup** in these runs. Timing includes input checks, normalisation, all three matrix calls, conversions, allocation, activations, class selection, and marker overhead. Model initialisation and the harness’s input copy are outside the interval. The [benchmark CSV](/data/assp/digit-inference-benchmarks.csv) contains all forty timed samples.

## What I would change next

Converting weights inside every matrix call remains part of the measured cost. I would investigate caching converted weights and reducing temporary allocation, then repeat the same accuracy and cycle comparisons.

This is a tested processor-model implementation. The chosen operation latencies and simulator cycles do not establish physical FPGA speed, area, or power consumption.

Digit samples in the original project figures are derived from Alpaydin and Kaynak’s UCI dataset under CC BY 4.0.
