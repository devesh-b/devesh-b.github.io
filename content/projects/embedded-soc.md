---
layout: project
title: "Embedded SoC (RV32I)"
description: "An RV32I core for a small SoC, with module-level simulation before and after synthesis to SkyWater SKY130."
category: "Processors and SoC"
tags: [Verilog, RISC-V, Yosys, SkyWater SKY130, Icarus Verilog]
---

## Overview

AlphaOneSoC is a general-purpose RV32I system-on-chip project written in Verilog, developed jointly with Abhiram Dasika. The goal is a small processor that accepts uploaded programs, with serial and GPIO peripherals around it. It is work in progress.

## Core structure

| Block | Function |
|---|---|
| Program counter and PC adder | Holds the PC, with an enable, and computes PC + 4 |
| Decoder and sign extender | Splits the instruction into fields and builds immediates |
| Controller | Drives register write, ALU source and operation, memory, branch and jump signals |
| Register file | 32-bit registers, two read ports |
| ALU | ADD, SUB, SLL, SLT, SLTU, XOR, SRL, SRA, OR, AND |
| Branch controller | Evaluates the branch condition from the two register values |
| Memory controller | Arbitrates instruction and data access on a shared memory interface |

A clock divider and a PWM block were also written as the start of the peripheral set.

## Verification and synthesis

Leaf modules have their own Verilog testbenches. They were simulated with Icarus Verilog from RTL, synthesised with Yosys to SkyWater SKY130 high-density standard cells, and simulated again from the gate-level netlist with the cell models.

## Status

Module-level work covers the adder, decoder, register file, control unit, ALU, branch controller and multiplexers. The integrated processor has not yet been verified, the peripherals are not integrated, and the design has not been hardened to layout.
