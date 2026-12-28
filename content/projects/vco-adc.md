---
layout: project
title: "VCO-Based ADC Architectures"
description: "Comparative design and analysis of LC-tank vs current-starved VCO-based ADCs."
category: "Data Converters and Precision Analogue"
tags: [Cadence, Mixed-Signal, ADC, SpectreRF, VCO]
doi: "10.1109/NKCon66957.2025.11345792"
---

## Overview

A VCO-based ADC turns the input voltage into a frequency and counts it. Most use a ring or current-starved oscillator. This study replaces that with a cross-coupled **LC-tank oscillator** and compares the two under the same simulation conditions in 180 nm CMOS, using Cadence Virtuoso.

Co-authored paper at **IEEE NKCon 2025**. DOI: [10.1109/NKCon66957.2025.11345792](https://doi.org/10.1109/NKCon66957.2025.11345792)

**Status: published, simulation only.**

## Architecture

<figure><img src="/assets/images/vcoadc-lcadc.png" alt="LC-tank VCO, buffer and counter" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>LC-tank VCO-ADC: oscillator, buffer and 8-bit reset counter. © 2025 IEEE.</figcaption></figure>

- A differential cross-coupled pair sustains the LC tank, and MOS varactors tune it from the input voltage.
- A common-drain buffer isolates the tank from the gate capacitance that follows.
- An inverter squares the signal, which clocks a D flip-flop counter that is reset at a fixed interval.
- The reference for comparison is a five-stage current-starved ring with the same counter readout.

| LC VCO element | Value |
|---|---|
| Cross-coupled pair | 550 nm / 180 nm |
| Varactors | 40 µm / 180 nm, area multiplied by 500 |
| Inductor | 100 pH |
| Capacitor | 43.967 pF |

## Results

| Metric | LC tank | Current-starved |
|---|---|---|
| Tuning range | 1.6 to 1.7 GHz (0 to 1.1 V) | 100 MHz to 1.6 GHz (0.4 to 1.2 V) |
| Fundamental to second harmonic | 67 dB | 17 dB |
| Jitter | 1.306 fs | 1.771 ps |
| Phase noise | −128.36 dBc/Hz | −97.02 dBc/Hz |
| Power | 21 mW | 1 mW |

The LC version is much cleaner spectrally and has far lower jitter and phase noise. The current-starved version uses about a twentieth of the power and is far more sensitive to the input voltage: a 0.1 GHz change needs about 95 mV against about 1 V.

<figure><img src="/assets/images/vcoadc-sweep-lc.png" alt="LC VCO transfer curve" style="max-width:min(100%,560px);margin-inline:auto"><figcaption>Voltage to frequency, LC tank. © 2025 IEEE.</figcaption></figure>
<figure><img src="/assets/images/vcoadc-sweep-cs.png" alt="Current-starved VCO transfer curve" style="max-width:min(100%,560px);margin-inline:auto"><figcaption>Voltage to frequency, current-starved. © 2025 IEEE.</figcaption></figure>
<figure><img src="/assets/images/vcoadc-pss-lc.png" alt="LC VCO-ADC harmonics" style="max-width:min(100%,560px);margin-inline:auto"><figcaption>Periodic steady-state spectrum, LC tank. © 2025 IEEE.</figcaption></figure>
<figure><img src="/assets/images/vcoadc-pss-cs.png" alt="Current-starved VCO-ADC harmonics" style="max-width:min(100%,560px);margin-inline:auto"><figcaption>Periodic steady-state spectrum, current-starved. © 2025 IEEE.</figcaption></figure>
