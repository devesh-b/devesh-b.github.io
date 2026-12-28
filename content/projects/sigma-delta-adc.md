---
layout: project
title: "Incremental Sigma-Delta ADC"
description: "A precision incremental converter for sensor readout, in design in SKY130."
category: "Data Converters and Precision Analogue"
tags: [sky130A, Switched-capacitor, ADC]
---

## Overview

A precision converter for ratiometric sensor readout, in the class of the MCP3421, designed in the open-source SkyWater SKY130 process.

**Status: block design in progress. Nothing has been fabricated.**

## Targets

These are design targets, not results.

| Metric | Target |
|---|---|
| Dynamic range | at least 84 dB at 15 SPS |
| Supply current | within 250 µA |
| Supply | 3.3 V |

## Architecture

<figure>
<svg viewBox="0 0 800 185" xmlns="http://www.w3.org/2000/svg" role="img" style="width:100%;max-width:800px;height:auto;" font-size="13" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" aria-label="Block diagram of the second-order incremental sigma-delta modulator: two integrators in cascade, a one-bit comparator, a decimator, and one-bit DAC feedback subtracted at the input of each integrator">
  <defs><marker id="sd-arr" viewBox="0 0 8 8" refX="7.2" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0.8L8 4L0 7.2Z" fill="currentColor" stroke="none"/></marker></defs>
  <g marker-end="url(#sd-arr)">
    <path d="M44 62H68"/><path d="M92 62H128"/><path d="M238 62H268"/><path d="M292 62H328"/><path d="M428 62H464"/><path d="M564 62H624"/><path d="M714 62H746"/>
    <path d="M594 62V150H482"/><path d="M392 150H80V74"/><path d="M280 150V74"/>
  </g>
  <circle cx="80" cy="62" r="12"/><circle cx="280" cy="62" r="12"/>
  <rect x="128" y="37" width="110" height="50" rx="4"/><rect x="328" y="37" width="100" height="50" rx="4"/><rect x="464" y="37" width="100" height="50" rx="4"/><rect x="624" y="37" width="90" height="50" rx="4"/><rect x="392" y="135" width="90" height="30" rx="4"/>
  <g stroke="none" fill="currentColor">
    <circle cx="594" cy="62" r="2.8"/><circle cx="280" cy="150" r="2.8"/>
    <g text-anchor="middle">
      <text x="183" y="58">Integrator 1</text><text x="183" y="75">(chopped)</text>
      <text x="378" y="66.500">Integrator 2</text>
      <text x="514" y="58">1-bit</text><text x="514" y="75">comparator</text>
      <text x="669" y="66.500">Decimator</text>
      <text x="437" y="154.500">1-bit DAC</text>
      <text x="60" y="52">+</text><text x="260" y="52">+</text><text x="95" y="88">−</text><text x="295" y="88">−</text>
    </g>
    <text x="38" y="66.500" text-anchor="end">Input</text><text x="603" y="112">bitstream</text><text x="752" y="66.500">Result</text>
  </g>
</svg>
<figcaption>Signal chain. The 1-bit DAC output is subtracted at the input of each integrator (cascade of integrators with feedback). All analogue signals are fully differential.</figcaption>
</figure>

<figure class="schematic-fig"><img src="/assets/images/sigma-delta-schematic.svg" alt="Switched-capacitor schematic of the second-order sigma-delta modulator"><figcaption>Simplified switched-capacitor schematic, drawn in Analog Canvas. Switches are ideal; amplifier chopping and the first-order mode are not shown.</figcaption></figure>

| Choice | Detail |
|---|---|
| Modulator | Second-order, switched-capacitor, cascade of integrators with feedback |
| Operation | Incremental: integrators reset before every conversion, so no result depends on the previous one |
| Signalling | Fully differential, 1-bit quantiser and feedback DAC |
| Reference | External and ratiometric |
| Offset and 1/f noise | Amplifier chopping, plus system chopping that swaps input polarity and averages pairs of conversions |
| Decimator | Cascade of integrators on chip: two accumulators cleared each conversion |
| Fallback | First-order mode that bypasses the second integrator |

A second-order incremental loop gains resolution roughly with the square of the number of clock cycles per conversion, so speed can be traded for resolution digitally, without changing the analogue circuits.

## Blocks

| Block | Design |
|---|---|
| Amplifiers | Folded-cascode OTA with chopper on the first stage and switched-capacitor common-mode feedback |
| Quantiser | StrongARM latched comparator |
| Sampling | Differential switches with an on-chip non-overlap clock generator |
| Biasing | Trimmed bandgap-type reference with start-up circuit |
| Digital | Verilog RTL for sequencing, chopping, configuration, decimation and a parallel readout bus, with level shifters between the 1.8 V and 3.3 V domains |

## Method

1. The specification was frozen from a Python behavioural model covering kT/C, 1/f and amplifier noise, settling and leakage.
2. The loop was then checked in tiered ngspice simulations.
3. Each block is designed against that specification and checked across process, voltage and temperature corners.
4. Golden vectors generated from the model define the expected behaviour of the digital logic.
