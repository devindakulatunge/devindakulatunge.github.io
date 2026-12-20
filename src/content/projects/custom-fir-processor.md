---
title: 'Custom FIR Processor: VHDL Design and FPGA Power Analysis'
shortTitle: Custom FIR Processor & Power Analysis
description: Designing a custom multiply and accumulate instruction in VHDL, reducing processor connections, and estimating FPGA power from simulated switching activity.
cardDescription: A custom VHDL instruction reduced audio filter cycles by 21.2%. The work connects C software, RTL verification, processor architecture and FPGA power analysis.
category: Computer architecture
status: RTL verified · Power estimated
year: '2026'
updated: '2026-12-20'
order: 2.75
image: /images/assp/fir-cycle-comparison.svg
imageIsSnapshot: true
imageWidth: 1600
imageHeight: 800
previewLabel: Recorded simulator results
imageAlt: Filter cycle comparison with a zero baseline. Scalar execution takes 5,394,931 cycles and the custom FIRMAC instruction takes 4,251,136 cycles, a 1.269 times speedup.
mediaCaption: Chart prepared from the submitted benchmark results. Both programs use the same extended processor and compiler settings; the comparison covers the filter payload.
tags: [VHDL, ModelSim, Quartus, PowerPlay, C, C++, TCE / OpenASIP, FPGA, Python]
role: C filter implementation, custom instruction and VHDL design, testbench development, processor connection optimisation, FPGA fitting and activity based power analysis.
contribution: Implemented and verified the FIRMAC hardware, compared processor execution, and traced the fitted design’s power estimate to its switching activity.
progress: Custom unit and architectural output checks passed. The processor was fitted for Cyclone III, with timing analysis and a post-fit simulation used for power estimation.
context: Individual course project · Application Specific Signal Processors · University of Oulu
repository: https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/custom-fir-processor
---

## From an audio filter to its hardware

An audio filter repeatedly multiplies a sample by a coefficient and adds the result to a running sum. I used that repeated calculation to explore how an instruction, its hardware implementation and the processor around it affect execution cost.

I implemented a 16 tap low pass FIR filter in C for 11,025 Hz audio, added a **FIRMAC** instruction to a transport-triggered architecture (TTA) processor, and wrote the instruction’s functional unit in VHDL. I then reduced the processor’s bus connections and used a fitted FPGA implementation to estimate power.

The main results were **21.2% fewer filter cycles**, **6% fewer socket-to-bus connections**, and a **155.19 mW total thermal power estimate** under the conditions below. These come from separate comparisons; the connection reduction is not a measured power saving.

## Defining the arithmetic before writing RTL

The filter processes 16,340 unsigned audio samples and preserves the 44 byte WAV header. Its symmetric coefficients use Q15 fixed point, with a sum of 32,768 for unity gain at zero frequency. Each input sample is centred by subtracting 128.

The custom instruction computes `a × b + c` and returns the low 32 bits. I bounded every partial sum by **4,632,064**, so the filter remains within the signed 32 bit range. The C implementation applies rounding and saturation when converting the accumulated result back to an audio byte.

## Implementing the custom instruction

The VHDL unit has three 32 bit inputs and one 32 bit output. A trigger captures the product and addend; the next enabled clock edge completes the addition. This gives a latency of two enabled clock edges, with a new independent operation accepted on each enabled cycle.

Operand loads can arrive separately or alongside the trigger. A simultaneous load uses the new operand directly. Global lock freezes the pipeline and operand registers, asynchronous reset clears the state, and the output holds its value between completed operations.

The ModelSim testbench passed **4,438 cycle vectors**, covering arithmetic boundaries, separate and simultaneous loads, consecutive triggers, stalls and reset. The native hardware database test also compared the VHDL implementation against the processor operation model.

## Measuring the complete filter

Both C programs ran on the same extended processor with `-O2`. The scalar version used ordinary arithmetic; the custom version called FIRMAC. Both produced all **16,384 output bytes exactly matching the reference**, including the header.

<div class="project-results" role="region" aria-label="FIR processor cycle comparison" tabindex="0">
  <table>
    <caption>Scalar and custom instruction comparison</caption>
    <thead><tr><th scope="col">Measurement</th><th scope="col">Scalar</th><th scope="col">FIRMAC</th></tr></thead>
    <tbody>
      <tr><th scope="row">Filter payload cycles</th><td>5,394,931</td><td>4,251,136</td></tr>
      <tr><th scope="row">Whole program cycles</th><td>5,395,663</td><td>4,251,868</td></tr>
      <tr><th scope="row">Bytes matching the reference</th><td>16,384 / 16,384</td><td>16,384 / 16,384</td></tr>
    </tbody>
  </table>
</div>

The payload speedup is **1.269×**. The simulator recorded 261,440 FIRMAC executions, matching 16,340 samples × 16 taps. Loads, address updates and stream I/O still take time, and each tap depends on the preceding sum. Accepting an independent operation each cycle therefore does not mean this filter completes one tap per cycle.

## Removing connections without losing correctness

I used the TCE ConnectionSweeper to remove three socket-to-bus routes while retaining the other processor structure. The selected architecture has **47 connections instead of 50**. All output bytes still match the reference.

<figure class="project-evidence project-evidence--processor">
  <a href="/images/assp/fir-optimized-prode.png" aria-label="Open the full original FIR processor screenshot">
    <img src="/images/assp/fir-optimized-prode.png" alt="Original Prode view of the reduced FIR processor, including the FIRMAC unit, register files, stream units and two buses." width="1000" height="1032" loading="lazy" />
  </a>
  <figcaption>The reduced architecture opened in Prode. The preview shows the top of the original screenshot; open it to inspect the full view.</figcaption>
</figure>

Whole program cycles fell slightly, from 4,382,645 to 4,366,305, a **0.37% reduction**. This experiment used `-O3` with a fixed inlining threshold and loop unrolling disabled. Its baseline is separate from the `-O2` instruction comparison above. Disabling unrolling also kept the program within the 4,096 word instruction memory.

## Estimating power from switching activity

I fitted the reduced FIRMAC system for a **Cyclone III EP3C25F324C6**. The system includes the processor, instruction and data memories, input memory, and stream/checksum monitor. ModelSim simulated the fitted netlist with annotated timing delays. I exported switching activity as VCD and used it in Quartus PowerPlay.

<div class="project-results" role="region" aria-label="FPGA power estimation conditions" tabindex="0">
  <table>
    <caption>Conditions behind the power estimate</caption>
    <thead><tr><th scope="col">Condition</th><th scope="col">Setting</th></tr></thead>
    <tbody>
      <tr><th scope="row">Clock</th><td>25 MHz, 40 ns period</td></tr>
      <tr><th scope="row">Core supply and junction temperature</th><td>1.20 V, fixed 85°C</td></tr>
      <tr><th scope="row">Device and I/O assumptions</th><td>Typical characteristics; 3.3 V LVTTL, default external loading</td></tr>
      <tr><th scope="row">Activity window</th><td>300 to 2,100 µs, a 1.8 ms interval after warmup</td></tr>
      <tr><th scope="row">Activity input</th><td>99.8% of toggle-rate data from simulation; 0.0% unknown-state time</td></tr>
    </tbody>
  </table>
</div>

<figure class="project-evidence">
  <a href="/images/assp/fir-power-breakdown.svg" aria-label="Open the FPGA power estimate chart at full size">
    <img src="/images/assp/fir-power-breakdown.svg" alt="PowerPlay estimated power: core static 96.68 mW, core dynamic 26.10 mW, and I/O 32.40 mW. Reported total thermal power is 155.19 mW." width="1400" height="880" loading="lazy" />
  </a>
  <figcaption>Chart prepared from the saved PowerPlay report. Components and total are rounded separately, giving a 0.01 mW difference when the displayed components are added.</figcaption>
</figure>

The fitted system uses 2,627 logic elements, 1,246 registers, 507,904 memory bits and 12 nine-bit multiplier elements. The 25 MHz timing constraints passed. Core static power contributes about 62% of the total; memory contributes 13.33 mW, about half of core dynamic power. Improving the arithmetic alone would therefore address only part of the system’s power use.

## What the evidence establishes

The full architectural simulation checks all 16,384 output bytes. The separate post-fit simulation checks 237 output bytes while collecting the stated activity window. The power result estimates that fitted design under those conditions. It is not a physical board measurement or an average over the full recording. PowerPlay’s “High” confidence describes the activity input quality, not a measured accuracy percentage.

The work connects instruction design to RTL behaviour, software execution and a power estimate with traceable inputs. A useful next experiment would compare scalar and FIRMAC hardware under identical fitting and activity conditions to determine whether the cycle reduction also reduces energy per processed sample.

## Report and implementation

Read the [ASSP final report (PDF)](/files/ASSP_Final_Report.pdf), inspect the [selected source and original result files](https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/custom-fir-processor), or download the [case study results as JSON](/data/assp/fir-processor-results.json).

The same course also included my [SIMD matrix processor](/work/simd-matrix-processor/) and [digit recognition processor](/work/digit-recognition-processor/) projects. Those pages cover their separate implementations and results.
