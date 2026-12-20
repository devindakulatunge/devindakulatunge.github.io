---
title: 'Custom FIR Processor: VHDL Design and FPGA Power Analysis'
shortTitle: Custom FIR Processor & Power Analysis
description: Designing a custom multiply and accumulate instruction in VHDL, reducing processor connections, and estimating FPGA power from simulated switching activity.
cardDescription: A custom VHDL instruction reduced audio filter cycles by 21.2%. A case study in arithmetic design, hardware debugging, controlled performance comparisons and FPGA power analysis.
category: Computer architecture
status: RTL verified · Power estimated
year: '2026'
updated: '2026-12-20'
order: 0
image: /images/assp/fir-cycle-comparison.svg
imageIsSnapshot: true
imageWidth: 1600
imageHeight: 800
previewLabel: Recorded simulator results
imageAlt: Filter cycle comparison with a zero baseline. Scalar execution takes 5,394,931 cycles and the custom FIRMAC instruction takes 4,251,136 cycles, a 1.269 times speedup.
mediaCaption: Chart prepared from the submitted benchmark results. Both programs use the same extended processor and compiler settings; the comparison covers the filter payload.
tags: [VHDL, ModelSim, Quartus, PowerPlay, C, C++, TCE / OpenASIP, FPGA, Python]
role: C filter implementation, custom instruction and VHDL design, testbench development, processor connection optimisation, FPGA fitting and activity based power analysis.
contribution: Designed and verified FIRMAC, resolved generated hardware interface mismatches, and checked performance and power against explicit test conditions.
progress: Custom unit and architectural output checks passed. The processor was fitted for Cyclone III, with timing analysis and a post-fit simulation used for power estimation.
context: Individual course project · Application Specific Signal Processors · University of Oulu
repository: https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/custom-fir-processor
---

## From an audio filter to its hardware

An audio filter repeatedly multiplies a sample by a coefficient and adds the result to a running sum. I used that repeated calculation to explore how an instruction, its hardware implementation and the processor around it affect execution cost.

I implemented a 16 tap low pass FIR filter in C for 11,025 Hz audio, added a **FIRMAC** instruction to a transport-triggered architecture (TTA) processor, and wrote the instruction’s functional unit in VHDL. I then reduced the processor’s bus connections and used a fitted FPGA implementation to estimate power.

The main results were **21.2% fewer filter cycles**, **6% fewer socket-to-bus connections**, and a **155.19 mW total thermal power estimate** under the conditions below. Each comparison kept a fixed reference output. I checked the arithmetic, instruction timing and actual output stream before interpreting a change in cycles or power.

## Defining the arithmetic before writing RTL

The filter processes 16,340 unsigned audio samples and preserves the 44 byte WAV header. Its symmetric coefficients use Q15 fixed point, with a sum of 32,768 for unity gain at zero frequency. Each input sample is centred by subtracting 128.

I chose a multiply and accumulate instruction because it combines the repeated arithmetic in each tap while leaving the filter’s numerical behaviour unchanged. Before committing to a 32 bit accumulator, I bounded every partial sum using the largest centred input magnitude and the sum of absolute coefficient values: `128 × 36,188 = 4,632,064`. This checks intermediate sums as well as the final result.

FIRMAC computes `a × b + c` and returns the low 32 bits. In VHDL, I explicitly select the low bits of the product so the hardware matches the C++ operation model’s wraparound rule. The filter’s range bound prevents that wraparound during the audio calculation. Rounding and saturation happen when converting the accumulated result back to an audio byte.

## Implementing the custom instruction

The VHDL unit has three 32 bit inputs and one 32 bit output. A trigger captures the product and addend; the next enabled clock edge completes the addition. This gives a latency of two enabled clock edges, with a new independent operation accepted on each enabled cycle.

One control case needs particular care: an operand can arrive on the same edge as the trigger. Reading only the saved operand register would use the previous value. I added a bypass that selects the incoming value when its load signal is asserted.

I tested the control sequence as well as the arithmetic. The vectors include loads during a stall, consecutive triggers, and reset while an operation is pending and global lock is asserted. An independent Python reference queues the expected mathematical result; the VHDL testbench checks the output after each edge and checks asynchronous reset before the next edge. **All 4,438 cycle vectors passed.** The native hardware database test also compared the implementation against the operation model.

## Resolving a hardware interface mismatch

The generated processor interface and the bundled FIFO entities represented the same one-bit control signals differently: a one-element vector versus a scalar. I resolved this with a small, repeatable adaptation script. It changes the affected port declarations and makes the internal logic explicitly use bit zero.

I kept copies of the original vendor files and recorded checksums before and after the change, so the repair could be inspected and reapplied after processor generation. The integrated processor and memory smoke test then checked 60 output bytes. I kept that result separate from the custom unit tests and the complete architectural output comparison below, because each exercises a different boundary.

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

## Investigating the optimisation results

The interconnect search exposed two practical constraints. First, aggressive loop unrolling exceeded the **4,096 word instruction memory**. I disabled unrolling for every candidate and kept the remaining compiler settings fixed, so the comparison isolated changes to the processor connections.

Second, removing a group of connections produced a 46-connection candidate with about **13% more cycles**, outside the 2% limit. Individual connection trials found a better tradeoff. I selected a design with **47 connections instead of 50**, while retaining the arithmetic units, data widths and other processor structure.

The search ended with “No fitting processor configurations were created,” even though its log and database contained accepted intermediate candidates. I checked the saved configurations, exported the selected architecture and reran its program. The search’s empty standard-output reference could not validate the FIFO output, so I compared **all 16,384 decoded output bytes** against the reference and checked that only the intended connections had changed.

<figure class="project-evidence project-evidence--processor">
  <a href="/images/assp/fir-optimized-prode.png" aria-label="Open the full original FIR processor screenshot">
    <img src="/images/assp/fir-optimized-prode.png" alt="Original Prode view of the reduced FIR processor, including the FIRMAC unit, register files, stream units and two buses." width="1000" height="1032" loading="lazy" />
  </a>
  <figcaption>The reduced architecture opened in Prode. The preview shows the top of the original screenshot; open it to inspect the full view.</figcaption>
</figure>

Whole program cycles fell from 4,382,645 to 4,366,305, a **0.37% reduction**, with every output byte matching. This experiment used `-O3`; its baseline is separate from the `-O2` instruction comparison. Fewer connections establish an architectural reduction, but do not by themselves establish a power saving.

## Estimating power from switching activity

I fitted the reduced FIRMAC system for a **Cyclone III EP3C25F324C6**. The system includes the processor, instruction and data memories, input memory, and stream/checksum monitor. ModelSim simulated the fitted netlist with annotated timing delays. I exported switching activity as VCD and used it in Quartus PowerPlay.

Before reusing a saved activity trace, my automation checks that it belongs to the fitted model, timing data and memory images being analysed. A changed circuit requires a new capture. I also checked activity coverage and unknown-state time alongside the power result, so the estimate could be traced to a defined workload and simulation window.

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

For the next iteration, I would examine memory activity alongside the arithmetic unit, because memory accounts for about half of core dynamic power. I would then compare scalar and FIRMAC hardware under identical fitting and activity conditions to determine whether fewer cycles also mean less energy per sample.

## Implementation and debugging evidence

The [selected source and original result files](https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/custom-fir-processor) include the VHDL unit, independent test-vector generator, FIFO adaptation script, connection-search log and activity consistency checks. The [case study results as JSON](/data/assp/fir-processor-results.json) contain the recorded measurements and power estimation conditions.

The same course also included my [SIMD matrix processor](/work/simd-matrix-processor/) and [digit recognition processor](/work/digit-recognition-processor/) projects. Those pages cover their separate implementations and results.
