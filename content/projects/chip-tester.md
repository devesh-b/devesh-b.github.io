---
layout: project
title: "C2S0257 Chip Tester"
description: "A bench tester for a 180 nm arithmetic accelerator chip."
category: "Silicon, Memory and Bring-up"
tags: [PCB, KiCad, RP2350, Bring-up]
---

## Overview

A bench tester for a 16-bit arithmetic accelerator with a triple-redundant multiply-accumulate unit, in fabrication in SCL 180 nm. The chip has no scan chain, JTAG or built-in self-test, so everything has to be driven and observed from outside. It is the work of a student team at PES University.

**Status: designed and checked in simulation. The board has not been fabricated or run on hardware.**

<figure><img src="/assets/images/tester-board.png" alt="3D render of the tester board" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>The main board (3D render).</figcaption></figure>

## How it works

- A PC program sends vector files over USB to a Raspberry Pi Pico 2 and shows a live dashboard; the board can also run a stored suite from its START button.
- The Pico applies each vector, generates the clock burst, then reads the outputs back with the clock stopped.
- Results appear on an OLED display and pass, fail and busy LEDs.

## Signal chain

| Stage | Implementation |
|---|---|
| Drive | Three 74LVC595 shift registers, 22 signals to the chip through 220 Ω series resistors |
| Readback | 1.8 V to 3.3 V translators (74AVC8T245) into three 74HC165 shift registers |
| Supplies | Two rails with DAC-trimmed regulators, INA219 voltage and current monitoring, over-voltage crowbar and sequencing interlock |
| Clock | Pico PIO through a Schmitt buffer on a 50 Ω line to the carrier by micro-coax; 66 MHz validated maximum in simulation |

## Board

A four-layer, 160 × 133 mm PCB designed in KiCad.

<figure><img src="/assets/images/tester-top.png" alt="Top view of the tester board" style="max-width:min(100%,620px);margin-inline:auto"><figcaption>Top view with the functional areas marked (3D render).</figcaption></figure>

## Carrier

The chip sits on a 50 × 50 mm four-layer plug-in carrier with its own decoupling and a resistor ID that the tester reads, so the main board is not tied to one package.

<figure><img src="/assets/images/tester-carrier.png" alt="3D render of the chip carrier" style="max-width:min(100%,480px);margin-inline:auto"><figcaption>Plug-in carrier for the QFN-64 chip (3D render).</figcaption></figure>

## What has been checked

| Item | State |
|---|---|
| Schematic | Electrical rule check clean; netlist checked against the interface contract |
| PCB layout | Routed and design rule check clean |
| Clock path signal integrity | Simulated only |
| Firmware | Runs against a software emulator only |
| Host software | Verified against a simulated board |
| Hardware bring-up | Not started |
