---
layout: project
title: "SCL 180 nm Arithmetic Accelerator Tape-out"
description: "A 16-bit arithmetic accelerator with triplicated MAC and adder, built on custom reversible-logic standard cells and taken to GDSII."
category: "Silicon, Memory and Bring-up"
tags: [SCL 180nm, Verilog, Genus, Innovus, Calibre]
---

## Overview

C2S0257 is a 16-bit arithmetic accelerator taped out in SCL 180 nm by a team of five from PES University, with the ChipIN Centre under the Chips to Startup programme. Devesh Bhaskaran was the lead designer.

**Status: in fabrication.**

## Architecture

A small state machine loads two 16-bit operands over a shared input bus. All arithmetic units see the same operands, and a 3-bit select chooses which result is registered onto the 16-bit output.

| Select | Output |
|---|---|
| 000 / 001 | Multiply-accumulate, lower / upper half |
| 010 / 011 | Product, lower / upper half |
| 100 | Sum |
| 101 / 110 | Quotient / remainder |

| Block | Implementation |
|---|---|
| Multiply-accumulate | Radix-4 Booth partial products, Dadda reduction, Kogge-Stone accumulation; three copies and a majority voter |
| Adder | Pipelined 16-bit Kogge-Stone; three copies and a majority voter |
| Multiplier | Pipelined 16 × 16 Dadda tree |
| Divider | 16-bit non-restoring, on a divided clock |

The logic uses custom Peres and Feynman reversible-gate standard cells.

## Fault tolerance

The multiply-accumulate unit and the adder are each triplicated with majority voting, so a fault confined to one copy is outvoted.

## Die and package

A 2 × 2 mm die with 63 bond pads in a 64-lead QFN, running from 1.8 V.

## Flow

Cadence Genus for synthesis, Innovus for place and route, Tempus for timing, and Siemens Calibre for physical verification, from RTL to GDSII in under two months for the February 2026 submission.

The bench tester for this chip is described on the [C2S0257 Chip Tester](/projects/chip-tester/) page.
