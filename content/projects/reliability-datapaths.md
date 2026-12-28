---
layout: project
title: "Fault-Tolerant MAC Datapaths"
description: "Three linked repositories: a multi-precision datapath, its protection, and the fault-injection tooling."
category: "Arithmetic, Reliability and Verification"
tags: [Verilog, Fault Tolerance, Formal, FPGA]
link: "https://github.com/devesh-b/fault-tolerant-datapath"
---

## Overview

Three linked repositories that ask one question: what does it cost to protect arithmetic hardware against bit flips, and what do you get for it? They go from the datapath itself, to the protection around it, to the tooling that injects faults.

## The datapath

[multiprecision-datapath](https://github.com/devesh-b/multiprecision-datapath) is a multiply-accumulate unit whose 16×16 datapath runs as one 16-bit, two 8-bit or four 4-bit lanes at runtime, sharing one 48-bit accumulator file that is partitioned per mode. Two architectures are built and formally proved equivalent, and measured through Yosys and through Vivado on an Artix-7.

- Vivado ranks the two architectures **opposite** to Yosys generic cells, which have no notion of a dedicated carry chain.
- Hand-written ripple and Kogge-Stone adders lose to an inferred `+`, because explicit carry logic locks the design out of the fast-carry path.
- At 16 bits the shared unit does not beat dedicated per-format units on area or timing; its advantage is throughput per operand port.
- Equivalence checking found a real difference at an unused mode encoding that 1.47 million directed simulation vectors did not.

## Protecting it

[fault-tolerant-datapath](https://github.com/devesh-b/fault-tolerant-datapath) checks the multiply-accumulate with a mod-3 residue and repairs the accumulator with Hamming SEC-DED. Triple-modular redundancy is built as the reference point.

- Every single-bit accumulator fault is repaired: 4000 of 4000 injections, with no added cycles.
- It costs 23.5% more LUTs for 92.3% coverage; triple redundancy costs 213% for 100%.
- The limit is timing rather than area: the decode sits in the accumulator loop, so the protected design misses a 10 ns clock.
- Anything reaching the sum as ±2^k is always caught, because 2^k is never divisible by 3. Only faults upstream of the multiplier can escape.

![Coverage against overhead](/assets/images/reliability-coverage.png)

### The scheme

Residue checking and error correction do different jobs. A 2-bit mod-3 residue travels alongside the datapath and is compared at the end, which is cheap because the residue of a binary number is the sum of its 2-bit groups. The 48-bit accumulator, the widest and longest-lived state, is stored as 55 bits under SEC-DED and repaired before it is read.

### Verification

| Check | Result |
|---|---|
| Fault-free protected and unprotected designs against the golden model | 1,467,310 vectors each, no errors and no false alarms |
| Single-error correction | 11,000 of 11,000 |
| Double-error detection | 169,200 of 169,200 |
| Rebuilt accumulate path against the original | formally proved equivalent |

### Campaign

One bit flipped for one cycle per trial, 4,000 trials per site.

| Fault site | Protected: silent corruption | Unprotected: silent corruption |
|---|---|---|
| Accumulator | 0% | 100% |
| Operand register | 30.85% | 97.12% |
| Product output | 0% | 100% |

### FPGA cost

| Design (Vivado, Artix-7) | LUTs | FFs | Register-to-register slack at 10 ns |
|---|---|---|---|
| Unprotected | 1525 | 48 | 5.40 ns |
| Residue + SEC-DED | 1883 | 55 | −0.08 ns |
| Triple redundancy | 4775 | 144 | 5.35 ns |

## Protection on demand

A small controller measures fault density and picks a level: retry on detection when things are quiet, execute twice and compare when they are not. Double execution recorded no silent corruption at any density tested, and the controller is 1.9% of the design. Adaptivity did not beat a well-chosen fixed level; its value is not needing to know the fault density in advance.

![Behaviour as fault density rises](/assets/images/reliability-degradation.png)

## Does inexactness buy robustness?

No. A flipped bit in fixed point is bounded by full scale, while a corrupted posit regime field can change a value enormously, and fewer bits did worse rather than better.

![Damage per bit flip across number formats](/assets/images/reliability-robustness.png)

## Protecting an array

For an array of MAC units, two checksum rows (algorithm-based fault tolerance) detected 3000 of 3000 transients. Locating the faulty element is harder: errors in the top accumulator bit make two elements indistinguishable, so detect-then-re-execute is used instead.

## Injecting faults

[fault-injection-harness](https://github.com/devesh-b/fault-injection-harness) gives each redundant register copy an inject port, so a testbench can flip any bit on any cycle. It shows the case where triple redundancy is defeated: the same bit flipped in two copies outvotes the correct one.
