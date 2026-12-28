---
layout: projects
title: Projects
categories:
- name: Data Converters and Precision Analogue
  key: converters
  blurb: ADCs and DACs, from schematic to layout.
  entries:
  - title: Incremental Sigma-Delta ADC
    description: Fully differential second-order incremental converter in sky130, design in progress.
    tags:
    - sky130A
    - Switched-capacitor
    - ADC
    slug: sigma-delta-adc
    status: In Progress
  - title: 8-bit Current-Steering DAC
    description: Binary-weighted DAC in 45 nm CMOS with a transimpedance output, laid out and simulated with extracted parasitics.
    tags:
    - Cadence Virtuoso
    - 45nm CMOS
    - DAC
    - Full-custom
    slug: current-steering-dac
    status: Coursework
  - title: VCO-Based ADC Architectures
    description: Comparative design and analysis of LC-tank vs current-starved VCO-based ADCs. Published at NKCon 2025.
    tags:
    - Cadence
    - Mixed-Signal
    - ADC
    - SpectreRF
    slug: vco-adc
    status: Published
  - title: 4-bit Flash ADC
    description: 4-bit flash ADC in gpdk180 with op-amp comparators, a bandgap reference and a Wallace-tree encoder, consuming
      5 mW.
    tags:
    - ADC
    - Wallace Tree
    - Cadence Virtuoso
    slug: flash-adc
    status: Open Source
- name: RF and Analogue Instrumentation
  key: rf
  blurb: Oscillators and measurement circuits.
  entries:
  - title: Low Phase Noise Quadrature DCO
    description: Dual superharmonic injection-locked quadrature DCO in 55nm CMOS for Ka-band LO synthesis. Published at APCCAS
      2025.
    tags:
    - Cadence Virtuoso
    - SpectreRF
    - 55nm CMOS
    - RF
    slug: quadrature-dco
    status: Published
  - title: Analogue Lock-in Amplifier
    description: Five-board lock-in amplifier designed, built and measured at Imperial College London.
    tags:
    - Analogue
    - PLL
    - LTspice
    - Measurement
    slug: lock-in-amplifier
    status: Coursework
- name: Silicon, Memory and Bring-up
  key: silicon
  blurb: Tape-outs, memory and test hardware.
  entries:
  - title: SCL 180 nm Arithmetic Accelerator Tape-out
    description: 16-bit accelerator with triplicated MAC and adder, taken from RTL to GDSII. In fabrication.
    tags:
    - SCL 180nm
    - Innovus
    - Calibre
    slug: scl-reversible-tapeout
    status: In Fabrication
  - title: 6T SRAM Array
    description: 6T SRAM cell and array in SkyWater SKY130A PDK, achieving a 5% improvement in read/write stability margins.
    tags:
    - Cadence Virtuoso
    - SkyWater SKY130A
    - SRAM
    - Layout
    slug: sram-array
    status: Open Source
  - title: C2S0257 Chip Tester
    description: Bench test board and software for the C2S0257 arithmetic accelerator chip. Not yet run on hardware.
    tags:
    - PCB
    - KiCad
    - RP2350
    - Bring-up
    slug: chip-tester
    status: In Progress
- name: Processors and SoC
  key: processors
  blurb: RISC-V cores and system integration.
  entries:
  - title: Embedded SoC (RV32I)
    description: RV32I RTL with module-level simulation and synthesis to SkyWater SKY130. Co-authored.
    tags:
    - SystemVerilog
    - Yosys
    - RISC-V
    - SKY130
    slug: embedded-soc
  - title: Single-Cycle RISC-V Processor
    description: Single-cycle RISC-V processor work from the Computer Organization teaching assistantship.
    tags:
    - RISC-V
    - Verilog
    - Teaching
    slug: risc-v-processor
- name: Arithmetic, Reliability and Verification
  key: arithmetic
  blurb: Datapaths, fault tolerance and testbenches.
  entries:
  - title: Fault-Tolerant MAC Datapaths
    description: A multi-precision datapath, its fault protection and the fault-injection tooling used to measure it.
    tags:
    - Verilog
    - Fault Tolerance
    - Formal
    - FPGA
    slug: reliability-datapaths
    status: Open Source
  - title: Flexible CLA Adder
    description: Modular carry look-ahead adder built from 4-bit blocks.
    tags:
    - SystemVerilog
    - CLA
    - RTL
    - Arithmetic
    slug: flex-cla
    status: Open Source
  - title: Layered Testbench — 4-bit Shift Register
    description: Structured SystemVerilog verification environment with generator, driver, monitor, interface, and scoreboard
      layers.
    tags:
    - SystemVerilog
    - Verification
    - UVM-style
    slug: layered-testbench
    status: Open Source
- name: Software
  key: software
  blurb: Earlier software work.
  entries:
  - title: ATM Management System
    description: Python ATM simulator with facial recognition as the authentication layer, using OpenCV, Tkinter, and MySQL.
    tags:
    - Python
    - OpenCV
    - MySQL
    - Biometrics
    slug: atm-management
    status: Open Source
---
