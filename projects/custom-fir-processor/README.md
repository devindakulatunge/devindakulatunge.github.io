# Custom FIR Processor and FPGA Power Analysis

Selected implementation and evidence from Devinda Kulatunge’s 2026 Application Specific Signal Processors project at the University of Oulu.

Read the [portfolio case study](https://devinda.io/work/custom-fir-processor/) for the design decisions, debugging examples, results and estimation conditions.

## Contents

| Path | Contents |
| --- | --- |
| `task5/rtl/firmac.vhdl` | Original VHDL multiply and accumulate unit |
| `task5/src`, `task5/include` | Original C filter and fixed point coefficients |
| `task5/target` | Original C++ operation model and operation definition |
| `task5/tests` | Original ModelSim testbench and 4,438 cycle vectors |
| `task5/tools/make_rtl_vectors.py` | Original deterministic vector generator |
| `task5/tools/fix_fifo_interfaces.py` | Original repair for scalar versus one-element-vector FIFO ports |
| `task2/tools/analyze_results.py` | Checks the actual output stream and isolates connection changes |
| `task6/tools` | Original activity capture, consistency checks and power workflow |
| `evidence` | Original result summaries, simulation logs and fitting/timing summaries |
| `plot_results.py` | Generates the portfolio charts from the recorded results |

The selected source files are copied unchanged from `ASSP_submission.zip`. Simulation logs use `.txt` filenames here; their contents are unchanged. The portfolio figures are newly plotted from those recorded results.

## Main results

* Scalar versus FIRMAC filter payload: 5,394,931 versus 4,251,136 cycles, using the same extended processor and `-O2` compilation.
* Interconnect experiment: 50 to 47 connections, with whole program cycles changing from 4,382,645 to 4,366,305. This is a separate `-O3` comparison.
* Full architectural output: 16,384 bytes matching the reference.
* ModelSim custom unit test: 4,438 cycle vectors passed.
* PowerPlay total thermal power estimate: 155.19 mW at 25 MHz, 1.20 V core supply and fixed 85°C junction temperature on Cyclone III EP3C25F324C6.

The power estimate uses a 1.8 ms activity window from an SDF-annotated post-fit simulation. That simulation checks 237 output bytes. It is distinct from the full architectural output comparison and is not a physical board measurement. The case study and `evidence/power-results.json` state the estimation conditions and limits.

## Debugging examples

* The FIRMAC vector generator exercises simultaneous operand loads, stalls and reset during a pending operation. Its expected results come from a mathematical reference that queues operations independently of the RTL pipeline stages.
* `task5/tools/fix_fifo_interfaces.py` adapts one-bit control ports to the generated processor interface. Original vendor file checksums are recorded in `evidence/fifo-adaptation-checksums.json`; the integrated smoke-test log is `evidence/processor-smoke.txt`.
* `evidence/connection-sweep.txt` records rejected bulk removals, accepted individual trials and the final no-fitting-configurations message. `task2/tools/analyze_results.py` checks the exported candidate’s real output stream and confirms that other architecture properties remain unchanged.
* `task6/tools/check_activity_model.py` checks the fitted model, timing data, memories and saved activity before reuse. `model_hash.py` permits only the explicitly documented presentation changes in the model export. A circuit change requires new activity.

The integration and power scripts are included for inspection in their original directory structure. They require the original hardware generation and simulation environment described below; this selection is not a standalone full-system build.

## Running the isolated VHDL test

The original test used ModelSim 10.1d. With a compatible ModelSim installation on the command path, run from this directory:

```sh
mkdir -p task5/build/rtl
cd task5/build/rtl
vlib work
vcom -93 ../../rtl/firmac.vhdl ../../tests/tb_firmac.vhdl
vsim -c work.tb_firmac -do 'onerror {quit -code 1 -f}; onbreak {quit -code 1 -f}; run 50 us; quit -code 0 -f'
```

The testbench resolves the vector file relative to `task5/build/rtl`. The recorded passing log is `evidence/firmac-modelsim.txt`. To regenerate the original vectors, first create `task5/results`, then run `python3 task5/tools/make_rtl_vectors.py` from this directory.

This selection supports inspection of the custom operation and its unit test. Rebuilding the complete fitted system additionally requires the original course TCE environment, hardware databases and licensed FPGA simulation libraries. Those tool installations and generated vendor files are not included here.

## Regenerating the portfolio charts

From this directory, with Python and Matplotlib installed:

```sh
python3 plot_results.py
```

The script writes both SVG charts into the portfolio’s `public/images/assp` directory and the combined result JSON into `public/data/assp`. It plots saved results and does not rerun processor or FPGA simulations.
