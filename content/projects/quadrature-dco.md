---
layout: project
title: "Low Phase Noise Quadrature DCO"
description: "Dual superharmonic injection-locked quadrature DCO in 55nm CMOS for Ka-band LO synthesis."
category: "RF and Analogue Instrumentation"
tags: [Cadence Virtuoso, SpectreRF, 55nm CMOS, RF, Oscillator]
doi: "10.1109/APCCAS67402.2025.11376789"
---

## Overview

A first-author simulation study of a quadrature digitally controlled oscillator (QDCO) in 55 nm low-power CMOS, tuning from 26.2 to 32.5 GHz, with Shashidhar Tantry.

Published at **IEEE APCCAS 2025**. DOI: [10.1109/APCCAS67402.2025.11376789](https://doi.org/10.1109/APCCAS67402.2025.11376789)

**Status: published, simulation only. Not fabricated.**

## Architecture

<figure><img src="/assets/images/dco-block.png" alt="Two coupled oscillator cores with low-side and high-side injection" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Two coupled cores with low-side and high-side injection. © 2025 IEEE.</figcaption></figure>

Two coupled LC oscillators produce outputs at 0°, 90°, 180° and 270°. Each is locked from both sides: a low-side source at half the output frequency (13.1 to 16.25 GHz) and a high-side source at twice it (52.4 to 65 GHz).

## Circuit

<figure><img src="/assets/images/dco-schematic.png" alt="Schematic of the two coupled oscillator cores" style="max-width:min(100%,440px);margin-inline:auto"><figcaption>Schematic of the proposed QDCO. © 2025 IEEE.</figcaption></figure>

| Devices | Role | Size |
|---|---|---|
| M1, M2, M7, M8 | Cross-coupled pairs | 13.5 µm / 60 nm |
| M3, M4, M9, M10 | Injection | 3 µm / 60 nm |
| M5, M6, M11, M12 | Quadrature coupling | 1.5 µm / 60 nm |

The tank inductor is 0.25 nH, the coupling ratio to the cross-coupled devices is 0.31, and the transconductance is set to 36 mS to cover tank losses across the tuning range. Low-threshold devices are used in the signal path and high-threshold devices in the control logic and bank switches.

## Digital tuning

<figure><img src="/assets/images/dco-capbank.png" alt="Coarse and fine switched-capacitor banks" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Coarse and fine switched-capacitor banks. © 2025 IEEE.</figcaption></figure>

A 7-bit word drives two binary-weighted switched MoM capacitor banks: 3 coarse bits select eight overlapping channels and 4 fine bits step within a channel, with a 1.5 fF unit capacitor.

<figure><img src="/assets/images/dco-tuning.png" alt="Frequency against the 7-bit control code" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Oscillation frequency against control code. © 2025 IEEE.</figcaption></figure>

## Simulated results

| Metric | Result |
|---|---|
| Frequency range | 26.2 to 32.5 GHz (21.46 %) |
| Phase noise at 100 kHz / 1 MHz / 10 MHz | −108.6 / −125.38 / −136.53 dBc/Hz |
| RMS jitter, 1 kHz to 60 MHz | 18.23 fs |
| Figure of merit at 1 MHz | −202.97 dBc/Hz |
| Quadrature phase error | below 1.2° RMS across the range |
| Power | 5.96 mW per core, 15 mW total, 1.2 V |

<figure><img src="/assets/images/dco-phasenoise.png" alt="Phase noise against offset frequency" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Phase noise at code 0000000. © 2025 IEEE.</figcaption></figure>
<figure><img src="/assets/images/dco-transient.png" alt="Start-up of the four quadrature outputs" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Start-up: the two cores lock into quadrature within about 200 ps. © 2025 IEEE.</figcaption></figure>
<figure><img src="/assets/images/dco-spectrum.png" alt="Output spectrum" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Output spectrum: the harmonics are more than 40 dB below the fundamental. © 2025 IEEE.</figcaption></figure>

## Next steps

Layout-level verification, PVT robustness and integration with frequency synthesis and calibration.
