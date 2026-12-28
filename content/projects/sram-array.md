---
layout: project
title: "6T SRAM Array"
description: "A 6T SRAM cell and array in the SkyWater SKY130A PDK."
category: "Silicon, Memory and Bring-up"
tags: [Cadence Virtuoso, SkyWater SKY130A, SRAM, Layout]
link: "https://github.com/devesh-b/SRAM-Array"
---

## Overview

A six-transistor SRAM cell and memory array in the open-source SkyWater SKY130A PDK, designed in Cadence Virtuoso. Tuning the cell improved its read/write stability margins by 5%.

Source: [github.com/devesh-b/SRAM-Array](https://github.com/devesh-b/SRAM-Array)

## The 6T cell

Two cross-coupled inverters hold the bit, and two access transistors, switched by the wordline, connect it to the bitline pair.

<figure>
<svg viewBox="0 0 700 260" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:700px;font-family:monospace;font-size:11px;" aria-label="6T SRAM cell schematic">
  <!-- VDD rail -->
  <line x1="200" y1="30" x2="500" y2="30" stroke="currentColor" stroke-width="1.6" opacity="0.40"/>
  <text x="350" y="22" text-anchor="middle" fill="currentColor" opacity="0.38" font-size="10">VDD</text>

  <!-- Left inverter: MP1 (PMOS) + MN1 (NMOS) -->
  <!-- MP1 PMOS -->
  <line x1="250" y1="30" x2="250" y2="60" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="236" y1="60" x2="264" y2="60" stroke="currentColor" stroke-width="1.6" opacity="0.45"/>
  <line x1="250" y1="60" x2="250" y2="80" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="224" y1="56" x2="224" y2="84" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="224" y1="70" x2="236" y2="70" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <circle cx="218" cy="70" r="3" fill="none" stroke="currentColor" stroke-width="1.1" opacity="0.40"/>
  <text x="196" y="74" text-anchor="end" fill="currentColor" opacity="0.38" font-size="9">Q̄</text>
  <text x="262" y="54" fill="currentColor" opacity="0.30" font-size="8">MP1</text>

  <!-- MN1 NMOS -->
  <line x1="250" y1="80" x2="250" y2="120" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="236" y1="100" x2="264" y2="100" stroke="currentColor" stroke-width="1.6" opacity="0.45"/>
  <line x1="224" y1="96" x2="224" y2="124" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="224" y1="110" x2="236" y2="110" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <text x="196" y="114" text-anchor="end" fill="currentColor" opacity="0.38" font-size="9">Q̄</text>
  <line x1="250" y1="120" x2="250" y2="140" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <text x="262" y="114" fill="currentColor" opacity="0.30" font-size="8">MN1</text>

  <!-- VSS -->
  <line x1="200" y1="140" x2="500" y2="140" stroke="currentColor" stroke-width="1.6" opacity="0.30"/>
  <text x="350" y="154" text-anchor="middle" fill="currentColor" opacity="0.28" font-size="10">VSS</text>

  <!-- Right inverter: MP2 (PMOS) + MN2 (NMOS) -->
  <line x1="450" y1="30" x2="450" y2="60" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="436" y1="60" x2="464" y2="60" stroke="currentColor" stroke-width="1.6" opacity="0.45"/>
  <line x1="450" y1="60" x2="450" y2="80" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="476" y1="56" x2="476" y2="84" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="464" y1="70" x2="476" y2="70" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <circle cx="482" cy="70" r="3" fill="none" stroke="currentColor" stroke-width="1.1" opacity="0.40"/>
  <text x="490" y="74" fill="currentColor" opacity="0.38" font-size="9">Q</text>
  <text x="420" y="54" text-anchor="end" fill="currentColor" opacity="0.30" font-size="8">MP2</text>
  <line x1="450" y1="80" x2="450" y2="120" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="436" y1="100" x2="464" y2="100" stroke="currentColor" stroke-width="1.6" opacity="0.45"/>
  <line x1="476" y1="96" x2="476" y2="124" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <line x1="464" y1="110" x2="476" y2="110" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <text x="490" y="114" fill="currentColor" opacity="0.38" font-size="9">Q</text>
  <line x1="450" y1="120" x2="450" y2="140" stroke="currentColor" stroke-width="1.2" opacity="0.42"/>
  <text x="420" y="114" text-anchor="end" fill="currentColor" opacity="0.30" font-size="8">MN2</text>

  <!-- Cross coupling wires: Q̄ gate → Q output, Q gate → Q̄ output -->
  <line x1="215" y1="70" x2="180" y2="70" stroke="currentColor" stroke-width="1" opacity="0.28"/>
  <line x1="180" y1="70" x2="180" y2="90" stroke="currentColor" stroke-width="1" opacity="0.28"/>
  <line x1="180" y1="90" x2="450" y2="90" stroke="currentColor" stroke-width="1" opacity="0.28"/>
  <circle cx="450" cy="90" r="2.5" fill="currentColor" opacity="0.38"/>
  <line x1="215" y1="110" x2="180" y2="110" stroke="currentColor" stroke-width="0.8" opacity="0.22"/>

  <line x1="485" y1="70" x2="520" y2="70" stroke="currentColor" stroke-width="1" opacity="0.28"/>
  <line x1="520" y1="70" x2="520" y2="90" stroke="currentColor" stroke-width="1" opacity="0.28"/>
  <line x1="250" y1="90" x2="520" y2="90" stroke="currentColor" stroke-width="1" opacity="0.22"/>
  <circle cx="250" cy="90" r="2.5" fill="currentColor" opacity="0.38"/>

  <!-- Access transistors MA1 and MA2 -->
  <!-- MA1 on BL side -->
  <line x1="160" y1="90" x2="180" y2="90" stroke="currentColor" stroke-width="1.2" opacity="0.38"/>
  <line x1="130" y1="86" x2="158" y2="86" stroke="currentColor" stroke-width="1.4" opacity="0.40"/>
  <line x1="130" y1="94" x2="158" y2="94" stroke="currentColor" stroke-width="1.4" opacity="0.40"/>
  <line x1="130" y1="80" x2="130" y2="100" stroke="currentColor" stroke-width="1.2" opacity="0.38"/>
  <line x1="100" y1="80" x2="100" y2="100" stroke="currentColor" stroke-width="1.2" opacity="0.35"/>
  <line x1="100" y1="90" x2="130" y2="90" stroke="currentColor" stroke-width="1.2" opacity="0.35"/>
  <line x1="130" y1="66" x2="130" y2="80" stroke="currentColor" stroke-width="1.1" opacity="0.35"/>
  <line x1="100" y1="66" x2="158" y2="66" stroke="currentColor" stroke-width="1.2" opacity="0.35"/>
  <text x="100" y="60" text-anchor="middle" fill="currentColor" opacity="0.40" font-size="9">WL</text>
  <text x="60" y="94" text-anchor="end" fill="currentColor" opacity="0.45" font-size="10" font-weight="bold">BL</text>
  <line x1="62" y1="90" x2="100" y2="90" stroke="currentColor" stroke-width="1.2" opacity="0.38"/>
  <text x="76" y="74" fill="currentColor" opacity="0.28" font-size="8">MA1</text>

  <!-- MA2 on BLB side -->
  <line x1="542" y1="90" x2="520" y2="90" stroke="currentColor" stroke-width="1.2" opacity="0.38"/>
  <line x1="542" y1="86" x2="570" y2="86" stroke="currentColor" stroke-width="1.4" opacity="0.40"/>
  <line x1="542" y1="94" x2="570" y2="94" stroke="currentColor" stroke-width="1.4" opacity="0.40"/>
  <line x1="570" y1="80" x2="570" y2="100" stroke="currentColor" stroke-width="1.2" opacity="0.38"/>
  <line x1="600" y1="80" x2="600" y2="100" stroke="currentColor" stroke-width="1.2" opacity="0.35"/>
  <line x1="570" y1="90" x2="600" y2="90" stroke="currentColor" stroke-width="1.2" opacity="0.35"/>
  <line x1="570" y1="66" x2="570" y2="80" stroke="currentColor" stroke-width="1.1" opacity="0.35"/>
  <line x1="542" y1="66" x2="600" y2="66" stroke="currentColor" stroke-width="1.2" opacity="0.35"/>
  <text x="570" y="60" text-anchor="middle" fill="currentColor" opacity="0.40" font-size="9">WL</text>
  <text x="630" y="94" fill="currentColor" opacity="0.45" font-size="10" font-weight="bold">BLB</text>
  <line x1="600" y1="90" x2="638" y2="90" stroke="currentColor" stroke-width="1.2" opacity="0.38"/>
  <text x="614" y="74" fill="currentColor" opacity="0.28" font-size="8">MA2</text>

  <!-- Labels -->
  <text x="250" y="175" text-anchor="middle" fill="currentColor" opacity="0.30" font-size="9">MP1 + MN1</text>
  <text x="250" y="186" text-anchor="middle" fill="currentColor" opacity="0.24" font-size="9">left inverter holds Q̄</text>
  <text x="450" y="175" text-anchor="middle" fill="currentColor" opacity="0.30" font-size="9">MP2 + MN2</text>
  <text x="450" y="186" text-anchor="middle" fill="currentColor" opacity="0.24" font-size="9">right inverter holds Q</text>

  <text x="350" y="230" text-anchor="middle" fill="currentColor" opacity="0.26" font-size="10">WL high → MA1/MA2 connect cell to BL/BLB for read or write</text>
  <text x="350" y="246" text-anchor="middle" fill="currentColor" opacity="0.22" font-size="10">β-ratio (PD/AC sizing) governs read stability vs write-ability trade-off</text>
</svg>
<figcaption>The six-transistor cell.</figcaption>
</figure>
