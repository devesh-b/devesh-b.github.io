---
layout: project
title: "Analogue Lock-in Amplifier"
description: "A five-board lock-in amplifier, taken from simulation to measurement."
category: "RF and Analogue Instrumentation"
tags: [Analogue, PLL, LTspice, Measurement]
---

## Overview

A lock-in amplifier recovers a small signal at a known frequency by multiplying it with a reference and averaging the product. Everything that is not at the reference frequency averages towards zero, so the instrument can read a signal that would otherwise be lost in noise.

This one was built for the ELEC70130 Advanced Instrumentation module at Imperial College London, by Devesh Bhaskaran and Gayathri Manoj, between October and December 2026. Each of its five boards was designed, simulated in LTspice, built and tested on its own before integration.

![The five assembled boards](/assets/images/lockin-instrument.png)

## Principle

The mixer multiplies the amplified signal by a ±1 square wave at the reference frequency and the filter averages the product. For a sine of peak Vp at phase φ to the reference, the DC output is

<p class="eq">V<sub>out</sub> = (2/π) · G · V<sub>p</sub> · cos φ = 0.637 · G · V<sub>p</sub> · cos φ</p>

## Architecture

![Signal and reference paths](/assets/images/lockin-blocks.png)

| Board | What it does | Main parts |
|---|---|---|
| Pre-amplifier | Differential gain of 10, 100, 1,000 or 10,000 | OPA27 input pair, TL072 |
| Low-pass filter | Two equal RC poles, break frequency 1 Hz down to 1 mHz | TL072 |
| Reference PLL | Squares the reference and regenerates it locked at 0° | LM311, CD4046BE |
| Phase delay | Shifts the reference through 0 to 360° | Two all-pass stages, LM311 |
| Mixer | Phase-sensitive detector that switches between +v and −v | CD4053B, TL074 |

## Pre-amplifier

A three-op-amp instrumentation amplifier followed by a non-inverting gain stage. Two OPA27s form the input pair, chosen for low noise and low 1/f corner; a TL072 provides the difference amplifier and the second stage. Links select gains of 10, 100, 1,000 and 10,000, a preset trims common-mode rejection, and series resistors with clamp diodes protect the inputs.

<figure><img src="/assets/images/lockin-circuit-preamp.png" alt="Pre-amplifier schematic"><figcaption>Pre-amplifier: protection, instrumentation stage, difference amplifier and second gain stage.</figcaption></figure>

| Metric | ×10 | ×100 | ×1,000 | ×10,000 |
|---|---|---|---|---|
| Gain, design | 10.01 | 101.1 | 1,012 | 10,221 |
| Gain, measured | 10.33 | 104.4 | 1,024 | 10,415 |
| −3 dB bandwidth (kHz) | 572 | 62.4 | 61.5 | 34.6 |

Also measured: CMRR at 50 Hz of 128 dB (×100) and 123 dB (×10,000), slew rate 4.15 V/µs, output clipping at +14.46 and −14.29 V, and output noise with the input grounded of 18.1 µV rms (×100) and 831 µV rms (×10,000).

<figure><img src="/assets/images/lockin-bandwidth.png" alt="Measured pre-amplifier magnitude and phase response"><figcaption>Measured frequency response on all four gains.</figcaption></figure>

## Low-pass filter

Two identical RC sections, each buffered by a follower so the second does not load the first: two equal real poles, so the step response has no overshoot and the roll-off is 40 dB per decade. The capacitor is a 10 µF film part, because electrolytic leakage next to the 10 MΩ resistor of the slowest range would collapse the DC gain.

<figure><img src="/assets/images/lockin-circuit-filter.png" alt="Switchable two-pole low-pass filter schematic"><figcaption>Low-pass filter with four resistor ranges.</figcaption></figure>

| R | Design f−3dB | Measured f−3dB |
|---|---|---|
| 10 kΩ | 1.024 Hz | 0.914 Hz |
| 100 kΩ | 102.4 mHz | 99.6 mHz |
| 1 MΩ | 10.24 mHz | 9.77 mHz |
| 10 MΩ | 1.024 mHz | 1.005 mHz |

## Reference PLL

An LM311 with hysteresis squares the incoming reference and a CD4046BE regenerates it through phase comparator II, which locks at 0° and cannot lock to a harmonic. An MCP6002 forms an active PI loop filter designed for a 100 Hz natural frequency and damping of about 0.7.

<figure><img src="/assets/images/lockin-circuit-pll.png" alt="PLL schematic"><figcaption>Reference squarer, CD4046BE and active loop filter.</figcaption></figure>

- Locks 1:1 from 200 Hz to 15 kHz on the top range, with phase error under 1° at 1 kHz and under 2° up to 15 kHz.
- A 10 to 11 kHz frequency step settles within 10 mV on the control voltage in 4.9 ms.
- The oscillator threshold measured 0.75 V against an assumed 1 V, so its gain is 3.54 kHz/V rather than 3.76 kHz/V.
- The comparator still gives a clean square wave from a 20 mV peak-to-peak input.

<figure><img src="/assets/images/lockin-vco.png" alt="PLL control voltage against frequency"><figcaption>Control voltage against frequency, design and measured.</figcaption></figure>

## Phase delay

A shaper rounds the square wave into a near-sine (gain −4.4, poles at 482 Hz and 7.96 kHz). Two all-pass stages then shift it at unity gain, with φ = −2·arctan(2πfRC) and R set from 4.7 kΩ to 505 kΩ; a switch adds 180°, and an LM311 squares the result. Every phase from 0 to 360° is reachable.

<figure><img src="/assets/images/lockin-circuit-delay.png" alt="Phase delay schematic"><figcaption>Shaper, two all-pass stages and output comparator.</figcaption></figure>

The measured phase settings at 1 and 10 kHz were within 5° of simulation, and the output duty cycle within 0.3 points of 50% at 1 kHz.

## Mixer

The amplified signal is buffered and inverted by a TL074, and a CD4053B switch selects +v or −v under the shifted reference, multiplying the signal by ±1.

<figure><img src="/assets/images/lockin-circuit-mixer.png" alt="Switching mixer schematic"><figcaption>Buffer, inverter and analogue switch.</figcaption></figure>

## Integration

Boards were added one at a time, and each stage had to pass before the next was joined: PLL, then phase delay, mixer, filter, pre-amplifier and finally the device under test. With the real reference path, nine phase settings landed within ±0.035 V of the theoretical cosine, with a null at 89.9°. The complete instrument reads −0.644 V with 5 mV of ripple on the 1 Hz filter.

![Output against reference phase](/assets/images/lockin-phase.png)

<figure><img src="/assets/images/lockin-scope.png" alt="Oscilloscope capture of the lock-in reading the reference resistor"><figcaption>The 1 kΩ reference reading at its peak phase: filter output (yellow), pre-amplifier output (green), reference (blue) and mixer output (pink).</figcaption></figure>

## Application: measuring a capacitor

The capacitor is placed between the signal generator and the pre-amplifier input, so the lock-in reads its current. A 1 kΩ resistor is measured first at its peak phase, then the capacitor at its own peak; the ratio removes the pre-amplifier gain. Two runs gave **100.2 nF and 101.6 nF** for a nominal 100 nF part, with the current phase between 86.6° and 86.9°.

![Lock-in readings for the resistor and capacitor](/assets/images/lockin-capacitor.png)

## Limitations and next steps

- The phase is set by hand and one component is measured at a time. A second mixer driven at 90° would give both quadratures together.
- Each PLL, delay and filter range covers about one decade, so a ganged range switch would make changing frequency simpler.
- A constant −11 mV offset in the mixer can be trimmed out.
