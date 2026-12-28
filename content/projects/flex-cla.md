---
layout: project
title: "Flexible CLA Adder"
description: "A parameterised adder built from 4-bit carry-look-ahead blocks, synthesised for an Intel MAX 10."
category: "Arithmetic, Reliability and Verification"
tags: [SystemVerilog, CLA, Quartus, MAX 10, ModelSim]
link: "https://github.com/devesh-b/Flex-CLA"
---

## Overview

A parameterised adder in SystemVerilog, built by generating a chain of identical 4-bit carry-look-ahead blocks. Written with Chiranjeevi G N at PES University, simulated in ModelSim and compiled in Quartus Prime for the Intel MAX 10 on a DE10-Lite board.

Source: [github.com/devesh-b/Flex-CLA](https://github.com/devesh-b/Flex-CLA)

## Block

Each 4-bit block forms bit propagate `P = A ^ B` and generate `G = A & B`, combines them into a group generate and group propagate, and produces the block carry as `Cout = G3:0 | (P3:0 & Cin)`.

## Scaling

The width parameter `N` sets an adder of 2^N bits. A generate loop instantiates one block per four bits, and each block carry feeds the next block, so carries look ahead inside a block and ripple between blocks. Widths of 8, 16, 32 and 64 bits (`N` = 3 to 6) were simulated; the upper limit came from the I/O count of the FPGA.

<figure><img src="/assets/images/cla-8bit.png" alt="Quartus RTL view of the 8-bit adder"><figcaption>Quartus RTL view at N = 3: two 4-bit blocks with the carry passed between them.</figcaption></figure>

## Implementation

| Item | 8-bit build (10M50DAF484C6GES) |
|---|---|
| Logic elements | 20 of 49,760 |
| Registers | 0 (combinational) |
| Pins | 26 |

## Known limitation

The block's sum output currently applies only the incoming block carry (`S = P ^ Cin`); the carries between bits inside a block still need to be generated and applied.
