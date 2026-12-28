---
layout: project
title: "8-bit Current-Steering DAC"
description: "A binary-weighted DAC with a transimpedance output, designed and laid out in 45 nm CMOS."
category: "Data Converters and Precision Analogue"
tags: [Cadence Virtuoso, 45nm CMOS, DAC, Full-custom]
---

## Overview

An 8-bit binary-weighted current-steering digital-to-analogue converter in the 45 nm GPDK at 1.0 V, with an on-chip reference, bias regulator, serial interface and transimpedance output. Coursework for Full-Custom IC Design at Imperial College London.

**Status: designed and laid out, DRC and LVS clean, simulated with extracted parasitics. Not fabricated.**

## Architecture

<figure><img src="/assets/images/dac-architecture.png" alt="Binary current core feeding a transimpedance amplifier"><figcaption>Binary core into the transimpedance summing node.</figcaption></figure>

The core sinks a code-weighted current from the summing node, which the op-amp holds at 0.4486 VDD. An offset resistor and a feedback resistor set the output:

**VOUT = VX + Rf (D × Iu − Ioff)**, with one LSB equal to Rf × Iu.

The current cells only ever see the summing node, so they keep 109 mV of headroom at every code and the op-amp drives the load. The reference voltage (0.6542 VDD) and VX are two taps of one resistor string, and every resistor is a whole number of unit segments (Rf = 16, Rref = 24, Roff = 22), so the output levels depend only on the supply and on resistor counts.

## Unit cell and matching

<figure><img src="/assets/images/dac-unitcell.png" alt="Unit current cell with switch pair and drivers" style="max-width:min(100%,430px);margin-inline:auto"><figcaption>Unit cell, switch pair and driver inverters.</figcaption></figure>

- Each 20 nA unit source is a stack of three nmos1v devices, W/L = 0.3/10 µm, in weak to moderate inversion.
- Size comes from a Pelgrom mismatch calculation: σ(I)/I = 1.43 %, giving a 3σ DNL of 0.68 LSB at the mid-code carry and a 3σ INL of 0.34 LSB.
- Bit b uses 2^b cells. A switch pair steers each source to the summing node or a dump node, with skewed drivers for make-before-break edges.

## Reference and bias

<figure><img src="/assets/images/dac-bias.png" alt="Reference amplifier and bias regulator"><figcaption>Reference OTA (left) and bias regulator (right).</figcaption></figure>

A two-stage OTA forces 0.346 VDD across the reference resistor, giving 1.28 µA (64 unit currents), and starts from all-zero nodes within 20 µs. Its second stage cut the systematic offset across corners from 5 to 0.56 mV. A second loop drives the shared gate of 64 unit stacks until their drain sits at VX, so bias and core stacks match (0.14 % copy error).

## Output amplifier

<figure><img src="/assets/images/dac-opamp.png" alt="Three-stage nested-Miller op-amp"><figcaption>Transimpedance op-amp.</figcaption></figure>

Three stages with nested-Miller compensation: a low-threshold nMOS input pair, a non-inverting second stage and a pMOS output stage with a 20-finger nMOS sink. Cm1 = 1.39 pF, Cm2 = 0.41 pF in series with 112.7 kΩ, and Cf = 3.49 pF across Rf. A folded cascode was rejected because it lost headroom at 125 °C.

## Serial interface

Eight shift flip-flops are clocked by the gated serial clock, and eight output flip-flops load on the falling edge of the latch signal. Setup and hold are below 20 ps.

## Two problems found in verification

- **Low-code oscillation:** a 2 to 3 MHz oscillation appeared at codes 4 to 28 although the phase margin looked healthy, because the loop gain crossed 0 dB a second time (gain margin −1.9 dB). A resistor in series with the second Miller capacitor gave at least 8 dB at every code.
- **40 kS/s hold:** the full-scale falling step was still slewing when the hold window opened, 1.272 mV from final value. Raising the output sink from 16 to 20 copies fixed it for 0.66 µW.

## Layout

<figure><img src="/assets/images/dac-layout.png" alt="Top-level layout"><figcaption>Top level, 301.1 × 157.1 µm.</figcaption></figure>
<figure><img src="/assets/images/dac-core.png" alt="Core current-source array" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>The 4 × 64 current-source array.</figcaption></figure>

The array has dummy end columns. The outer rows alternate bits 7 and 6 and the inner rows interleave bits 1 to 5 between bit 7 cells, point-symmetric about the centre, so the centroids of bits 1 to 7 coincide and linear gradients cancel. The resistors are one interleaved array of unit segments with dummies. The serial logic sits in a double guard ring on separate supplies, away from the summing node. All 14 blocks were extracted; the largest parasitics are 42.6 fF on the summing node, 38.7 fF on the output and 30.7 fF on the bias line, with 75.6° phase margin after extraction.

## Results

Typical corner, 27 °C, 1.0 V, 20 kΩ in parallel with 10 pF.

| Metric | Schematic | Extracted | Target |
|---|---|---|---|
| Output range (V) | 0.049 to 0.964 | 0.049 to 0.958 | 0.05 to 0.95, ±5 mV |
| Peak INL / DNL (LSB) | 0.011 / 0.011 | 0.135 / 0.035 | below 1 |
| Slowest settling (µs) | 5.30 | 6.55 | |
| Worst hold error, 40 kS/s (mV) | 0.33 | 0.65 | 1.2 or less |
| Power at 10 kS/s (µW) | 41.2 | 41.0 | below 60 |
| Area (mm²) | 0.047 | 0.047 | below 0.050 |

<figure><img src="/assets/images/dac-linearity.png" alt="INL and DNL against code" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>INL and DNL against code, schematic and extracted.</figcaption></figure>

<figure><img src="/assets/images/dac-settling.png" alt="Full-scale updates at 40 kS/s" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Full-scale steps at 40 kS/s, schematic and extracted, with the ±1.2 mV band.</figcaption></figure>
<figure><img src="/assets/images/dac-pvt.png" alt="Settling and hold error across corners and temperature"><figcaption>Extracted design across five corners and three temperatures.</figcaption></figure>


## What is still open

The extracted design passes every static check across process corners and temperature, but misses the update-rate check at every −40 °C point, and by one or two frames at 27 °C in two corners. Mismatch is not covered by these simulations; a hand estimate suggests about 1 % of dies would fall outside the output-range target.
