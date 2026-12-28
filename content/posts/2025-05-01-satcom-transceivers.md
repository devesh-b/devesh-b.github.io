---
layout: post
title: "SATCOM transceivers — how they work and where the hard problems are"
date: 2025-05-01
description: "A technical overview of satellite communication transceiver architecture, with a focus on Ka-band systems and the open IC design problems that still don't have clean answers."
tags: [RF, SATCOM, circuits, research]
---

Satellite communication has been around long enough to feel solved. It isn't.

The basic picture is familiar: a ground terminal uplinks a modulated RF carrier to a satellite, which amplifies, frequency-shifts, and retransmits it back down to a different ground location. But the IC-level reality — building the transceiver that does this work — involves a tightly coupled set of constraints that get harder, not easier, as the industry moves toward higher frequencies, higher modulation orders, and lower-orbit constellations.

This is a brief technical survey of how Ka-band SATCOM transceivers are structured and where the genuinely open problems sit.

## The basic architecture

<figure id="fig-satcom-1">
  <svg class="bf" viewBox="0 0 560 196" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ka-band receive chain with the local oscillator" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="w" d="M40 78V30M28 30H52L40 50L28 30"/>
    <path class="w" d="M40 78L84 78"/>
    <path class="w" d="M84 56L126 78L84 100Z"/>
    <path class="w" d="M126 78L162 78"/>
    <circle class="w" cx="176" cy="78" r="14"/>
    <path class="w t" d="M169 71L183 85"/>
    <path class="w t" d="M169 85L183 71"/>
    <path class="w" d="M190 78L228 78"/>
    <path class="w" d="M228 56L270 78L228 100Z"/>
    <path class="w t" d="M222 102L258 52"/>
    <path class="f" d="M258 52L256.7 57.9L252.9 55.1Z"/>
    <path class="w" d="M270 78L308 78"/>
    <rect class="w" x="308" y="58" width="58" height="40" rx="3"/>
    <text x="337" y="82.5" text-anchor="middle">ADC</text>
    <path class="w" d="M366 78L398 78"/>
    <path class="f" d="M404 78L397.6 80.7L397.6 75.3Z"/>
    <rect class="w" x="404" y="52" width="122" height="52" rx="3"/>
    <text x="465" y="75" text-anchor="middle">Digital</text>
    <text x="465" y="92" text-anchor="middle">baseband</text>
    <text x="100" y="48" text-anchor="middle">LNA</text>
    <text x="176" y="54" text-anchor="middle">Mixer</text>
    <text x="240" y="48" text-anchor="middle">VGA</text>
    <rect class="w" x="132" y="144" width="88" height="38" rx="3"/>
    <text x="176" y="167.5" text-anchor="middle">LO (PLL)</text>
    <path class="w" d="M176 144L176 100"/>
    <path class="f" d="M176 93L178.7 99.4L173.3 99.4Z"/>
    <path class="w" d="M92 163L124 163"/>
    <path class="f" d="M131 163L124.6 165.7L124.6 160.3Z"/>
    <text x="86" y="167.5" text-anchor="end" class="s">Reference</text>
    <text x="14" y="120" class="s m">Ka-band RF</text>
    <text x="232" y="122" class="s m">IF or baseband</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 1.</strong> Ka-band receive chain. The low-noise amplifier largely sets the noise figure, the mixer translates the signal to IF or baseband with the local oscillator, and a variable-gain amplifier scales it for the ADC. Every receive and transmit path depends on the same LO.</figcaption>
</figure>

Most modern Ka-band ground terminal transceivers use a heterodyne or direct-conversion architecture. The receive chain runs: antenna → LNA → mixer (downconversion from Ka-band to IF or baseband) → variable gain amplifier → ADC → digital baseband. The transmit chain mirrors this, with a PA at the output stage.

At Ka-band (17–21 GHz downlink, 27–31 GHz uplink for most SATCOM allocations), several things become immediately painful.

**Path loss.** Free-space path loss scales as the square of frequency. At 30 GHz you're already fighting roughly 20 dB more loss than at 3 GHz. This puts heavy pressure on both the LNA noise figure on receive and the PA output power and efficiency on transmit. A 1 dB improvement in LNA NF directly improves link margin by 1 dB — which is why the LNA is the most specification-sensitive block in the receive chain.

**Local oscillator phase noise.** The LO is the frequency reference of the transceiver — any phase noise it carries corrupts the demodulated constellation at baseband. An LO that's adequate for QPSK becomes a bottleneck when you're trying to sustain 256APSK, the densest constellation that DVB-S2X defines. At 30 GHz, even a well-designed PLL accumulates more absolute phase error than at lower frequencies simply because the division ratio from a crystal reference is larger — multiply a 100 MHz reference up to 30 GHz and you've raised the in-band phase noise of the reference by 20·log(300) ≈ 49.5 dB.

**I/Q mismatch.** Direct-conversion architectures are attractive for integration density but sensitive to amplitude and phase imbalance between the I and Q paths. At Ka-band, even small layout asymmetries produce measurable EVM degradation. Calibration helps but costs area and power.

## Technology choices: GaAs vs. CMOS

Until recently, Ka-band SATCOM front-ends were almost exclusively built in GaAs or SiGe BiCMOS — process nodes with high f<sub>t</sub>/f<sub>max</sub>, good PA efficiency, and low noise figures. The cost is integration density: a full transceiver in GaAs is a multi-chip module, not a single die.

The research push of the past several years has been toward standard CMOS implementations. The first Ka-band SATCOM transceiver in standard CMOS was demonstrated by Okada's group at Tokyo Institute of Technology, using a direct-conversion architecture with dual-channel RX for polarization and frequency duplexing [[1]](#references). The motivation is clear: CMOS allows co-integration of the analog RF front-end with the digital baseband, reducing board area, power, and cost — all critical for mass-market LEO terminal scenarios.

The penalty is that CMOS transistors have lower f<sub>max</sub> than SiGe HBTs at equivalent nodes, and CMOS PAs suffer efficiency problems at mm-wave due to low supply voltages and lossy substrates. These aren't insurmountable, but they require architectural creativity — stacked PA topologies, transformer-based power combining, and careful LO distribution to manage phase noise across the die.

## The LEO problem

<figure id="fig-satcom-2">
  <svg class="bf" viewBox="0 0 560 240" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Low Earth orbit and geostationary orbit drawn to scale" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <circle cx="84" cy="120" r="66.4" class="f" style="opacity:.1"/>
    <circle class="w" cx="84" cy="120" r="66.4"/>
    <text x="84" y="124.5" text-anchor="middle">Earth</text>
    <circle class="w t ca" cx="84" cy="120" r="72.1"/>
    <path class="w t d cb" d="M509.1 10A439.1 439.1 0 0 1 509.1 230"/>
    <path class="w t cb" d="M150.4 120L514.1 120"/>
    <path class="w t ca" d="M150.4 120L153.6 101.3"/>
    <rect class="f" x="147.4" y="117" width="6" height="6"/>
    <rect class="fb" x="519.1" y="116" width="8" height="8"/>
    <path class="w k cb" d="M523.1 105L523.1 115"/>
    <path class="w k cb" d="M523.1 125L523.1 135"/>
    <circle class="fa" cx="153.6" cy="101.3" r="3"/>
    <path class="fa" d="M128.4 63.2L135.1 65L131.8 69.3Z"/>
    <path class="w t" d="M155.6 98.3L204 62"/>
    <text x="208" y="60" class="fa">LEO satellite, ~550 km up,</text>
    <text x="208" y="77" class="fa">moving at 7.5 km/s</text>
    <text x="356.8" y="111" text-anchor="middle" class="fb">35,786 km</text>
    <text x="511.1" y="154" text-anchor="end" class="fb">GEO satellite,</text>
    <text x="511.1" y="171" text-anchor="end" class="fb">fixed in the sky</text>
    <path class="w t" d="M153.4 124L176 168"/>
    <text x="180" y="177">Ground terminal</text>
    <path class="w t" d="M210 216L314.2 216"/>
    <path class="w t" d="M210 212L210 220"/>
    <path class="w t" d="M314.2 212L314.2 220"/>
    <text x="322.2" y="220.5" class="s">10,000 km</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 2.</strong> The two orbits drawn to scale, with an Earth radius of 6371 km. A geostationary satellite sits 35,786 km up and holds its place in the sky, so the beam is pointed once. A LEO satellite at about 550 km crosses the sky at 7.5 km/s, so the terminal has to steer its beam continuously.</figcaption>
</figure>

Geostationary satellites sit at 35,786 km and don't move relative to the ground — beam pointing is a one-time calibration. LEO constellations (Starlink, OneWeb, and their successors) orbit at 500–1,200 km. From a ground terminal's perspective, the satellite is continuously moving across the sky. A terminal serving a LEO constellation must use electronically steered phased arrays that can redirect the beam in microseconds.

This changes the transceiver problem significantly. The IC is no longer a single-beam device — it's one element in an array of potentially hundreds, each needing its own phase-shifted LO, its own PA, its own LNA. Per-element power budget becomes extremely tight. A 256-element array at 500 mW per element is a 128 W system — impractical for a consumer terminal. Getting per-element consumption below 50–100 mW while maintaining adequate EIRP and noise figure is an active research problem.

Phase shifter design is another constraint. Analog phase shifters based on varactors or switched networks add noise and nonlinearity. Digital phase shifters quantize phase to discrete steps, introducing quantization lobes in the beam pattern. At Ka-band, 4-bit phase resolution is a common compromise — but whether this is sufficient for high-order modulation in crowded LEO scenarios is still being studied [[2]](#references).

## Open problems

From an IC design perspective, these are the problems without consensus solutions:

**LO synthesis at mm-wave with low phase noise and low power.** A fractional-N PLL synthesizing 30 GHz from a 100 MHz crystal uses a divide ratio of 300. In-band noise from the reference, phase detector and divider is raised by about 49.5 dB at the output. Sub-integer spur management and Σ-Δ quantization noise in the fractional divider both become critical. Injection-locked oscillators and sub-harmonic techniques offer paths to lower power, but at the cost of reduced lock range and less frequency agility [[3]](#references).

**PA efficiency at Ka-band in CMOS.** Power-added efficiency for CMOS PAs at Ka-band typically sits in the 20–35% range, compared to 40–50% achievable in GaAs. For phased-array element budgets, this delta matters enormously. Outphasing, Doherty, and envelope tracking architectures all have mm-wave implementations in the literature, but none has cleanly solved the efficiency-linearity trade-off at the required power levels for high-order modulation.

**Wideband operation for multi-orbit terminals.** A terminal that can serve both GEO (narrow beam, high EIRP, tight phase noise) and LEO (wide scan, lower per-element power, fast frequency switching) has a very different specification set than one optimised for either. The LO synthesizer must cover a wide frequency range while maintaining phase noise performance across the band — a fundamentally difficult combination.

**Doppler in LEO.** A satellite at 7.5 km/s relative to the ground produces significant Doppler shift at Ka-band — up to roughly ±700 kHz on a 30 GHz carrier, changing sign during each pass — that the receiver's carrier tracking loop must acquire and follow continuously. This places requirements on loop bandwidth and VCO tuning range that interact directly with phase noise optimisation.

---

My own work on low phase-noise quadrature DCOs at Ka-band [[4]](#references) sits directly in the LO synthesis problem — specifically, using dual superharmonic injection to achieve quadrature accuracy with lower phase noise penalty than conventional approaches. The connection to SATCOM is direct: a cleaner LO means a cleaner constellation, means higher sustainable modulation order, means more bits per second through the link. That is the thread I am following toward doctoral research.

If you are working on related problems — LO design, phased array integration, or CMOS mm-wave circuits — I would be glad to compare notes.

---

## References {#references}

[1] Okada, K. et al., "A Ka-Band CMOS SATCOM Transceiver," *ISSCC 2020*. DOI: [10.1109/ISSCC19947.2020.9063018](https://doi.org/10.1109/ISSCC19947.2020.9063018)

[2] Sadhu, B. et al., "A 28GHz 32-Element TRX Phased-Array IC With Concurrent Dual-Polarized Operation," *ISSCC 2017*. DOI: [10.1109/ISSCC.2017.7870404](https://doi.org/10.1109/ISSCC.2017.7870404)

[3] Analog Devices, "Small Form Factor SATCOM Solutions," *Technical Article*, 2025.

[4] Bhaskaran, D. and Tantry, S., "Design of a Low Phase Noise Quadrature DCO Using Dual Superharmonic Injection in 55nm CMOS for Ka-Band Applications," *APCCAS 2025*. DOI: [10.1109/APCCAS67402.2025.11376789](https://doi.org/10.1109/APCCAS67402.2025.11376789)
