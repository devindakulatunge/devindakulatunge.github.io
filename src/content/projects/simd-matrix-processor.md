---
title: SIMD Matrix Multiplication on a Custom Processor Model
shortTitle: SIMD Matrix Multiplication
description: Implementing fixed-point and Float16 matrix arithmetic in C, extending a TTA processor model with two-lane operations, and comparing numerical correctness with simulator cycle counts.
cardDescription: A C matrix library and custom processor operations, comparing scalar and two-lane execution through independent numerical tests and recorded benchmarks.
category: Computer architecture
status: Implemented · Simulator tested
year: '2026'
updated: '2026-11-24'
order: 3
image: /images/assp/matrix-architecture.svg
bannerImage: /images/assp/matrix-banner.svg
imageAlt: Simplified two-lane matrix-processing architecture, with recorded 16 by 16 Float16 simulator cycles falling from 147616 to 118874.
mediaCaption: Architecture illustration · Recorded 16 × 16 Float16 full-call cycles on the processor simulator.
tags: [C, C++, Python, TCE / OpenASIP, SIMD, Fixed point, Float16, Linux]
role: Numerical design, C matrix kernels, C++ processor-operation models, independent reference tests, and benchmark analysis.
contribution: Developed the numerical kernels, two-lane processor operations, and tests comparing correctness, precision, and execution cost.
progress: Scalar and SIMD implementations are complete, with recorded host tests, target simulations, and a clean rebuild.
context: Individual course project · Application Specific Signal Processors · University of Oulu
---

## One calculation, four implementations

Matrix multiplication is a useful place to study the connection between software and processor design. The calculation stays the same, while the number format and available operations change its accuracy and execution cost.

I built a C library with fixed-point and Float16 arithmetic, each with scalar and two-lane SIMD versions. SIMD means one operation processes multiple values. Here, the two lanes calculate adjacent output columns, with an ordinary scalar path handling an odd final column.

Keeping the caller interface the same made the comparison practical. Input matrices arrive as Float32 arrays; each implementation performs its own conversion and returns the same output shape. The benchmark therefore reflects the cost of using that arithmetic through the library, including the work around the multiplication itself.

## Making the arithmetic explicit

For **fixed point**, each input matrix gets its own power-of-two scale and signed 16-bit values. Products feed a wider accumulator before a final conversion to Float32. The old compiler exposed a four-byte `long long`, so I represented the wide sum with two 32-bit words and explicit carry handling.

For **Float16**, input conversion, every multiplication, and every addition round to the 16-bit format. Each SIMD lane retains the scalar addition order. Preserving that order lets me compare scalar and SIMD results bit for bit.

The interface also has a clear failure contract: invalid inputs, numerical overflow, or allocation failure leave the caller’s output unchanged.

## Extending the processor model

I used the course TCE toolchain, now developed as [OpenASIP](https://openasip.org/), to describe and simulate a transport-triggered architecture, or TTA. The model has three 32-bit buses and 32 general registers. I added two-lane arithmetic and explicit Float16 operation behaviour in C++.

Early probes found that the installed half-conversion path failed on 2,046 nonzero subnormal encodings, the smallest representable half-precision values. I introduced an explicit binary16 model and checked all 63,488 finite encodings. Scalar and SIMD use that same arithmetic model and processor configuration.

<figure class="project-evidence project-evidence--processor">
  <a href="/images/assp/processor-prode.png" aria-label="Open the original processor-model screenshot">
    <img src="/images/assp/processor-prode.png" alt="Actual TTA Processor Designer view of the tested architecture, showing function units, register files, and three buses." width="1000" height="1030" loading="lazy" />
  </a>
  <figcaption>Actual model opened in Prode. This view shows the top of the original screenshot; open it to inspect the architecture.</figcaption>
</figure>

## Checking the result before comparing speed

Independent Python references check the numerical policies separately from the C implementation. The recorded host suite includes 2,046 matrix API comparisons. Target evidence covers 246 matrix calls across 41 cases, 24 guard checks, and packed-operation counts checked against the expected work.

The tests include rectangular matrices, odd columns, very small values, overflow, overlapping buffers, and allocation failures. Scalar and SIMD results match bit for bit within each format on the tested cases. A clean extraction also reproduced the target outputs and cycle counts.

## What the measurements showed

<figure class="project-evidence">
  <a href="/images/assp/matrix-cycles.svg" aria-label="Open the matrix benchmark chart at full size">
    <img src="/images/assp/matrix-cycles.svg" alt="Recorded full-call simulator cycles for 16 by 16 matrices: Float16 scalar 147616 and SIMD 118874; fixed-point scalar 244690 and SIMD 225047." width="900" height="520" loading="lazy" />
  </a>
  <figcaption>Recorded 16 × 16 benchmark. The interval includes the matrix call, conversion, allocation, and the same marker overhead in both variants.</figcaption>
</figure>

<div class="project-results" role="region" aria-label="Matrix benchmark results" tabindex="0">
  <table>
    <caption>16 × 16 matrix multiplication</caption>
    <thead><tr><th scope="col">Arithmetic</th><th scope="col">Scalar cycles</th><th scope="col">SIMD cycles</th><th scope="col">Speedup</th></tr></thead>
    <tbody>
      <tr><th scope="row">Float16</th><td>147,616</td><td>118,874</td><td>1.242×</td></tr>
      <tr><th scope="row">Fixed point</th><td>244,690</td><td>225,047</td><td>1.087×</td></tr>
    </tbody>
  </table>
</div>

The gain depends on the workload. The two smallest fixed-point cases took slightly longer with SIMD. Packing, conversion, stores, and wide accumulation still contribute to the total cost. The [complete benchmark CSV](/data/assp/matrix-benchmarks.csv) includes all four matrix shapes and their numerical errors.

## Testing and scope

I checked the work through independent numerical references, executed tests, and target traces.

These results describe an architectural simulation with selected operation latencies. They do not establish an FPGA clock rate, silicon area, or measured power consumption. The next step would be implementing and verifying the operation hardware before drawing those conclusions.

The same library and processor model are used in my [handwritten-digit recognition project](/work/digit-recognition-processor/).
