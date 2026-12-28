---
layout: project
title: "Layered Testbench for 4-bit Shift Register"
description: "A layered SystemVerilog testbench structure for a 4-bit shift register."
category: "Arithmetic, Reliability and Verification"
tags: [SystemVerilog, Verification, Testbench]
link: "https://github.com/devesh-b/Layered_Testbench_4_Bit_Shift_Register"
---

## Overview

A class-based SystemVerilog testbench, organised in the layers that UVM formalises, built around a small design so that the structure is the point of the exercise.

Source: [github.com/devesh-b/Layered_Testbench_4_Bit_Shift_Register](https://github.com/devesh-b/Layered_Testbench_4_Bit_Shift_Register)

## Design under test

A 4-bit register with asynchronous reset and synchronous parallel load. When not loading, it shifts left by one and fills with zero.

```verilog
always @(posedge clk or posedge reset) begin
  if (reset)     shift_register <= 4'b0000;
  else if (load) shift_register <= parallel_data_in;
  else           shift_register <= {shift_register[2:0], 1'b0};
end
```

| Port | Direction | Width | Function |
|---|---|---|---|
| `clk` | in | 1 | Rising-edge clock |
| `reset` | in | 1 | Asynchronous clear, active high |
| `load` | in | 1 | Parallel load when high, shift when low |
| `parallel_data_in` | in | 4 | Value to load |
| `serial_data_out` | out | 4 | The full register contents |

## Testbench structure

<figure>
<svg viewBox="0 0 560 200" role="img" aria-label="Transaction flow through the testbench" style="width:100%;max-width:560px;font-family:monospace;font-size:12px" fill="none" stroke="currentColor" stroke-width="1.3">
<rect x="10" y="20" width="120" height="40" rx="5"/><text x="70.0" y="44.0" text-anchor="middle" fill="currentColor" stroke="none">Generator</text>
<rect x="220" y="20" width="120" height="40" rx="5"/><text x="280.0" y="44.0" text-anchor="middle" fill="currentColor" stroke="none">Driver</text>
<rect x="430" y="20" width="120" height="40" rx="5"/><text x="490.0" y="44.0" text-anchor="middle" fill="currentColor" stroke="none">Interface</text>
<rect x="430" y="140" width="120" height="40" rx="5"/><text x="490.0" y="164.0" text-anchor="middle" fill="currentColor" stroke="none">Shift register</text>
<rect x="220" y="140" width="120" height="40" rx="5"/><text x="280.0" y="164.0" text-anchor="middle" fill="currentColor" stroke="none">Monitor</text>
<rect x="10" y="140" width="120" height="40" rx="5"/><text x="70.0" y="164.0" text-anchor="middle" fill="currentColor" stroke="none">Scoreboard</text>
<path d="M130 40H214"/><path d="M220 40l-7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M340 40H424"/><path d="M430 40l-7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M490 60V134"/><path d="M490 140l-4 -7h8z" fill="currentColor" stroke="none"/>
<path d="M430 160H346"/><path d="M340 160l7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M220 160H136"/><path d="M130 160l7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M460 60V100H280V134"/><path d="M280 140l-4 -7h8z" fill="currentColor" stroke="none"/>
</svg>
<figcaption>Transaction flow through the testbench.</figcaption>
</figure>

| Component | Role |
|---|---|
| Transaction | Randomised `load` and 4-bit parallel data, with load on about one cycle in four |
| Generator | Randomises transactions and puts them in a mailbox |
| Driver | Drives one transaction per clock through a clocking block |
| Monitor | Samples the interface every cycle and forwards it through a second mailbox |
| Scoreboard | Predicts the output from the inputs alone, compares every cycle and collects coverage |
| Environment | Builds the components and runs them in parallel |

The interface has separate clocking blocks for the driver and the monitor, which fix the signal directions and sampling times for each side.

## Stimulus

```systemverilog
rand logic       load;
rand logic [3:0] parallel_data_in;

// Load about one cycle in four, so that shifting gets exercised too
constraint load_mix { load dist {1'b1 := 1, 1'b0 := 3}; }
```

A uniform choice would reload the register every other cycle and rarely shift a value all the way out. Weighting shift three to one gives longer shift runs.

## Timing

The driver writes through a clocking block, so each new stimulus is applied just after a clock edge. The monitor samples with a 1-step input skew: the inputs it records are the ones the register captures on that edge, and the output is the value just before it. The scoreboard therefore compares first and then predicts the next value.

## Checking

```systemverilog
if (trans.serial_data_out !== expected) begin
  errors++;
  $error("expected %h, got %h", expected, trans.serial_data_out);
end

// Predict the output after this clock edge from the inputs only
expected = trans.load ? trans.parallel_data_in : {expected[2:0], 1'b0};
```

The model is built only from monitored inputs, so a fault in the design cannot leak into the expected value. A covergroup records the `load` and data values that were exercised.

## Results

| Run | Cycles | Mismatches |
|---|---|---|
| Design as written | 200 | 0 |
| Shift direction deliberately reversed | 200 | 84 |

The second run shows that the scoreboard actually catches a broken design.

## Running it

```sh
verilator --binary --timing --top-module top design.sv testbench.sv
./obj_dir/Vtop
```
