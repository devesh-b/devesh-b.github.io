---
layout: post
title: "Current-mode op-amps: getting around the gain-bandwidth limit"
date: 2026-12-28
description: "Why a voltage-feedback op-amp trades bandwidth for gain, how a current-feedback op-amp largely avoids that trade, and what you give up in return."
tags: [analog, circuits, amplifiers]
---

Ask an ordinary op-amp for ten times more gain and you get roughly ten times less bandwidth. It is one of the first trade-offs anyone meets in analogue design. The current-feedback amplifier (CFA), the best known of the current-mode op-amps, is built so that gain and bandwidth can be set almost independently. This post shows why, and what it costs [[1]](#references) [[2]](#references).

## Where the limit comes from

A voltage-feedback amplifier (VFA) senses a difference in voltage and multiplies it by an open-loop gain that falls with frequency, usually with a single dominant pole. In the non-inverting configuration with gain G = 1 + Rf/Rg, only a fraction 1/G of the output is fed back. Less feedback means less loop gain, and the closed loop runs out of it at a lower frequency:

<p class="eq">f<sub>−3 dB</sub> ≈ GBW / G</p>

The product of gain and bandwidth is fixed by the amplifier, typically by the input transconductance and the compensation capacitor.

## Change what is fed back

A CFA treats its two inputs very differently. The non-inverting input is a high-impedance buffer input. The inverting input is the *output* of that buffer, so it has a low impedance, and the signal that matters is the **current** flowing through it. That error current is mirrored into a high-impedance node, where it develops a voltage across a large transimpedance Z(s), and an output buffer drives the load.

<figure id="fig-cfa-1">
  <svg class="bf" viewBox="0 0 560 250" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Small-signal model of a current-feedback amplifier in the non-inverting configuration" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <rect class="w t d" x="135" y="28" width="320" height="150" rx="6"/>
    <text x="445" y="168" text-anchor="end" class="s m">CFA</text>
    <circle class="w" cx="48" cy="60" r="3"/>
    <text x="40" y="64.5" text-anchor="end"><tspan class="i">V</tspan><tspan class="u" dy="3.5">in</tspan></text>
    <path class="w" d="M51 60L185 60"/>
    <path class="w" d="M185 60L185 78"/>
    <path class="w" d="M167 78L203 78L185 104Z"/>
    <text x="210" y="94">×1</text>
    <path class="w" d="M185 104L185 107L190 109.5L180 114.5L190 119.5L180 124.5L190 129.5L180 134.5L185 137L185 140"/>
    <text x="197" y="126"><tspan class="i">r</tspan><tspan class="u" dy="3.5">n</tspan></text>
    <text x="142" y="55" class="s">+</text>
    <text x="142" y="135" class="s">−</text>
    <path class="w" d="M185 140L70 140"/>
    <circle class="f" cx="105" cy="140" r="2.6"/>
    <path class="f" d="M116 140L122.4 137.3L122.4 142.7Z"/>
    <text x="121" y="131" text-anchor="middle"><tspan class="i">i</tspan><tspan class="u" dy="3.5">n</tspan></text>
    <path class="w" d="M70 140L70 153L75 155.5L65 160.5L75 165.5L65 170.5L75 175.5L65 180.5L70 183L70 196"/>
    <path class="w" d="M61 196L79 196"/>
    <path class="w" d="M64 200L76 200"/>
    <path class="w" d="M67 204L73 204"/>
    <text x="57" y="172" text-anchor="end"><tspan class="i">R</tspan><tspan class="u" dy="3.5">g</tspan></text>
    <path class="w" d="M105 140L105 222"/>
    <path class="w" d="M105 222L282.5 222L285 217L290 227L295 217L300 227L305 217L310 227L312.5 222L490 222"/>
    <text x="297" y="210" text-anchor="middle"><tspan class="i">R</tspan><tspan class="u" dy="3.5">f</tspan></text>
    <path class="w" d="M490 222L490 70"/>
    <path class="w" d="M300 88L320 108L300 128L280 108Z"/>
    <text x="300" y="103" text-anchor="middle" class="s">+</text>
    <text x="300" y="122" text-anchor="middle" class="s">−</text>
    <path class="w" d="M300 128L300 150"/>
    <path class="w" d="M291 150L309 150"/>
    <path class="w" d="M294 154L306 154"/>
    <path class="w" d="M297 158L303 158"/>
    <path class="w" d="M300 88V70H352"/>
    <text x="328" y="113"><tspan class="i">Z</tspan>(<tspan class="i">s</tspan>) · <tspan class="i">i</tspan><tspan class="u" dy="3.5">n</tspan></text>
    <path class="w" d="M352 52L388 70L352 88Z"/>
    <text x="365" y="74.5" text-anchor="middle">×1</text>
    <path class="w" d="M388 70L522 70"/>
    <circle class="f" cx="490" cy="70" r="2.6"/>
    <circle class="w" cx="525" cy="70" r="3"/>
    <text x="533" y="74.5"><tspan class="i">V</tspan><tspan class="u" dy="3.5">o</tspan></text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 1.</strong> Model of a current-feedback amplifier with its feedback network. A unity-gain buffer with output resistance <em>r</em><sub>n</sub> drives the inverting input from the non-inverting one. The error current <em>i</em><sub>n</sub> that flows out of the inverting input sets the voltage <em>Z</em>(<em>s</em>)·<em>i</em><sub>n</sub> at the gain node, and a second buffer drives the output.</figcaption>
</figure>

Writing the node equation at the inverting input, with r<sub>n</sub> the output resistance of the input buffer, gives

<p class="eq">V<sub>o</sub> / V<sub>in</sub> = G / (1 + (R<sub>f</sub> + r<sub>n</sub>·G) / Z(s))</p>

Model Z(s) as a large resistance in parallel with a small capacitance C. The bandwidth is then

<p class="eq">f<sub>−3 dB</sub> ≈ 1 / (2π (R<sub>f</sub> + r<sub>n</sub>·G) C)</p>

If r<sub>n</sub> is small compared with Rf/G, the gain G has almost dropped out. The feedback resistor Rf sets the bandwidth, and Rg sets the gain.

## Inside the amplifier

The classic circuit is short enough to follow by eye. It is simplified here: the bias current sources are drawn as ideal and the output buffer as a triangle.

<figure id="fig-cfa-2">
  <svg class="bf" viewBox="0 0 560 330" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Simplified transistor-level current-feedback amplifier" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="w" d="M88 25L420 25"/>
    <path class="w" d="M88 305L420 305"/>
    <text x="428" y="29.5">+<tspan class="i">V</tspan><tspan class="u" dy="3.5">CC</tspan></text>
    <text x="428" y="309.5">−<tspan class="i">V</tspan><tspan class="u" dy="3.5">EE</tspan></text>
    <path class="w k" d="M85 100L85 124"/>
    <path class="w" d="M85 106L105 94"/>
    <path class="w" d="M85 118L105 130"/>
    <path class="f" d="M90 103L94.4 96.9L97.4 102Z"/>
    <path class="w k" d="M85 206L85 230"/>
    <path class="w" d="M85 212L105 200"/>
    <path class="w" d="M85 224L105 236"/>
    <path class="f" d="M102 234.2L94.6 233.2L97.6 228.1Z"/>
    <path class="w" d="M85 112H70V218H85"/>
    <circle class="w" cx="45" cy="165" r="3"/>
    <path class="w" d="M48 165L70 165"/>
    <circle class="f" cx="70" cy="165" r="2.6"/>
    <text x="38" y="169.5" text-anchor="end">In+</text>
    <circle class="w" cx="105" cy="58" r="11"/>
    <path class="w t" d="M105 52.5L105 61"/>
    <path class="f" d="M105 64.5L102.9 59.4L107.1 59.4Z"/>
    <path class="w" d="M105 25L105 47"/>
    <path class="w" d="M105 69L105 94"/>
    <circle class="f" cx="105" cy="94" r="2.6"/>
    <text x="122" y="62.5" class="s"><tspan class="i">I</tspan></text>
    <circle class="w" cx="105" cy="272" r="11"/>
    <path class="w t" d="M105 266.5L105 275"/>
    <path class="f" d="M105 278.5L102.9 273.4L107.1 273.4Z"/>
    <path class="w" d="M105 236L105 261"/>
    <path class="w" d="M105 283L105 305"/>
    <circle class="f" cx="105" cy="236" r="2.6"/>
    <text x="122" y="276.5" class="s"><tspan class="i">I</tspan></text>
    <path class="w" d="M105 130L105 142"/>
    <path class="w k" d="M98 142L112 142"/>
    <text x="117" y="146" class="s">−<tspan class="i">V</tspan><tspan class="u" dy="3.5">EE</tspan></text>
    <path class="w" d="M105 200L105 188"/>
    <path class="w k" d="M98 188L112 188"/>
    <text x="117" y="190" class="s">+<tspan class="i">V</tspan><tspan class="u" dy="3.5">CC</tspan></text>
    <path class="w k" d="M165 118L165 142"/>
    <path class="w" d="M165 124L185 112"/>
    <path class="w" d="M165 136L185 148"/>
    <path class="f" d="M182 146.2L174.6 145.2L177.6 140.1Z"/>
    <path class="w k" d="M165 188L165 212"/>
    <path class="w" d="M165 194L185 182"/>
    <path class="w" d="M165 206L185 218"/>
    <path class="f" d="M170 191L174.4 184.9L177.4 190Z"/>
    <path class="w" d="M105 94H140V130H165"/>
    <path class="w" d="M105 236H140V200H165"/>
    <path class="w" d="M185 148L185 165"/>
    <path class="w" d="M185 182L185 165"/>
    <circle class="f" cx="185" cy="165" r="2.6"/>
    <path class="w" d="M185 165L262 165"/>
    <circle class="w" cx="265" cy="165" r="3"/>
    <text x="273" y="169.5">In−</text>
    <path class="f" d="M240 165L233.6 167.7L233.6 162.3Z"/>
    <text x="228" y="157" text-anchor="middle"><tspan class="i">i</tspan><tspan class="u" dy="3.5">n</tspan></text>
    <path class="w k" d="M205 50L205 74"/>
    <path class="w" d="M205 56L185 44"/>
    <path class="w" d="M205 68L185 80"/>
    <path class="f" d="M200 53L192.6 52L195.6 46.9Z"/>
    <path class="w k" d="M360 50L360 74"/>
    <path class="w" d="M360 56L380 44"/>
    <path class="w" d="M360 68L380 80"/>
    <path class="f" d="M365 53L369.4 46.9L372.4 52Z"/>
    <path class="w" d="M185 44L185 25"/>
    <path class="w" d="M380 44L380 25"/>
    <path class="w" d="M205 62L360 62"/>
    <path class="w" d="M228 62V96H185"/>
    <circle class="f" cx="228" cy="62" r="2.6"/>
    <circle class="f" cx="185" cy="96" r="2.6"/>
    <path class="w" d="M185 80L185 112"/>
    <path class="w k" d="M205 256L205 280"/>
    <path class="w" d="M205 262L185 250"/>
    <path class="w" d="M205 274L185 286"/>
    <path class="f" d="M188 284.2L192.4 278.1L195.4 283.2Z"/>
    <path class="w k" d="M360 256L360 280"/>
    <path class="w" d="M360 262L380 250"/>
    <path class="w" d="M360 274L380 286"/>
    <path class="f" d="M377 284.2L369.6 283.2L372.6 278.1Z"/>
    <path class="w" d="M185 286L185 305"/>
    <path class="w" d="M380 286L380 305"/>
    <path class="w" d="M205 268L360 268"/>
    <path class="w" d="M228 268V234H185"/>
    <circle class="f" cx="228" cy="268" r="2.6"/>
    <circle class="f" cx="185" cy="234" r="2.6"/>
    <path class="w" d="M185 250L185 218"/>
    <path class="w" d="M380 80L380 250"/>
    <circle class="f" cx="380" cy="165" r="2.6"/>
    <path class="w" d="M380 165L442 165"/>
    <circle class="f" cx="411" cy="165" r="2.6"/>
    <path class="w" d="M411 165L411 186.5"/>
    <path class="w" d="M402 186.5L420 186.5"/>
    <path class="w" d="M402 192.5L420 192.5"/>
    <path class="w" d="M411 192.5L411 214"/>
    <path class="w" d="M402 214L420 214"/>
    <path class="w" d="M405 218L417 218"/>
    <path class="w" d="M408 222L414 222"/>
    <text x="425" y="194"><tspan class="i">C</tspan></text>
    <text x="396" y="156" text-anchor="middle"><tspan class="i">Z</tspan></text>
    <path class="w" d="M442 147L478 165L442 183Z"/>
    <text x="455" y="169.5" text-anchor="middle">×1</text>
    <path class="w" d="M478 165L512 165"/>
    <circle class="w" cx="515" cy="165" r="3"/>
    <text x="523" y="169.5">Out</text>
    <text x="79" y="103" text-anchor="end" class="s">Q<tspan class="u" dy="3.5">1</tspan></text>
    <text x="79" y="236" text-anchor="end" class="s">Q<tspan class="u" dy="3.5">2</tspan></text>
    <text x="194" y="133" class="s">Q<tspan class="u" dy="3.5">3</tspan></text>
    <text x="194" y="205" class="s">Q<tspan class="u" dy="3.5">4</tspan></text>
    <text x="176" y="66" text-anchor="end" class="s">Q<tspan class="u" dy="3.5">5</tspan></text>
    <text x="389" y="66" class="s">Q<tspan class="u" dy="3.5">6</tspan></text>
    <text x="176" y="272" text-anchor="end" class="s">Q<tspan class="u" dy="3.5">7</tspan></text>
    <text x="389" y="272" class="s">Q<tspan class="u" dy="3.5">8</tspan></text>
    <text x="294" y="52" text-anchor="middle" class="s m">current mirror</text>
    <text x="294" y="288" text-anchor="middle" class="s m">current mirror</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 2.</strong> Simplified current-feedback amplifier. Followers Q<sub>1</sub> and Q<sub>2</sub>, each biased by a current source <em>I</em>, shift In+ up and down by one base-emitter drop and drive Q<sub>3</sub> and Q<sub>4</sub>, a push-pull follower whose joined emitters are In−. The mirrors Q<sub>5</sub>/Q<sub>6</sub> and Q<sub>7</sub>/Q<sub>8</sub> copy the collector currents of Q<sub>3</sub> and Q<sub>4</sub> to the gain node Z, whose capacitance <em>C</em> sets the dominant pole. The output buffer, drawn as a triangle, is usually a second copy of the input stage.</figcaption>
</figure>

- **Input stage.** Two emitter followers, Q1 and Q2, shift In+ up and down by one base-emitter drop. They drive a push-pull pair of followers, Q3 and Q4, which shift it back, so In− follows In+ and Q3 and Q4 idle at a current set by the two sources. In+ sees two bases, so it is high impedance. In− is the joined emitters of Q3 and Q4, so it is low impedance.
- **Current mirrors.** Whatever current the outside network pulls from In−, Q3 and Q4 have to supply. The difference between their collector currents is the error current, and the mirrors copy it to one node.
- **High-impedance node.** The mirror outputs meet at Z. Its resistance gives the DC transimpedance, and its capacitance C sets the dominant pole.
- **Output buffer.** A second follower stage drives the load without loading the Z node.

For bipolar followers, r<sub>n</sub> is roughly the emitter resistances of Q3 and Q4 in parallel, V<sub>T</sub> / (2·I<sub>C</sub>). At 1 mA per side and room temperature that is about 13 Ω, before base and contact resistance add to it. More bias current lowers r<sub>n</sub> and keeps bandwidth flatter with gain, at the cost of power. In CMOS the same structure uses source followers, whose lower transconductance makes r<sub>n</sub> larger, so the gain dependence shows up sooner.

The mirrors matter as much as the input pair. Their internal capacitances add poles beyond the dominant one, and those poles decide how small the feedback resistance can be before the phase margin runs out.

## A worked example

Take illustrative values of Rf = 1 kΩ, C = 2 pF and r<sub>n</sub> = 30 Ω, and compare with a voltage-feedback amplifier that has the same bandwidth at unity gain. These are calculated from the formulas above, not measured.

| Gain | Rf + r<sub>n</sub>·G | Current feedback | Voltage feedback |
|---|---|---|---|
| 1 | 1030 Ω | 77 MHz | 77 MHz |
| 2 | 1060 Ω | 75 MHz | 39 MHz |
| 5 | 1150 Ω | 69 MHz | 15 MHz |
| 10 | 1300 Ω | 61 MHz | 8 MHz |

<figure id="fig-cfa-3">
  <svg class="bf" viewBox="0 0 560 402" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Calculated gain against frequency at closed-loop gains of 1, 2, 5 and 10: voltage feedback above, current feedback below, on the same frequency axis" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="g" d="M104.6 30L104.6 175"/>
    <path class="w t" d="M104.6 175L104.6 172"/>
    <path class="g" d="M124.9 30L124.9 175"/>
    <path class="w t" d="M124.9 175L124.9 172"/>
    <path class="g" d="M139.2 30L139.2 175"/>
    <path class="w t" d="M139.2 175L139.2 172"/>
    <path class="g" d="M150.4 30L150.4 175"/>
    <path class="w t" d="M150.4 175L150.4 172"/>
    <path class="g" d="M159.5 30L159.5 175"/>
    <path class="w t" d="M159.5 175L159.5 172"/>
    <path class="g" d="M167.2 30L167.2 175"/>
    <path class="w t" d="M167.2 175L167.2 172"/>
    <path class="g" d="M173.9 30L173.9 175"/>
    <path class="w t" d="M173.9 175L173.9 172"/>
    <path class="g" d="M179.7 30L179.7 175"/>
    <path class="w t" d="M179.7 175L179.7 172"/>
    <path class="g" d="M219.6 30L219.6 175"/>
    <path class="w t" d="M219.6 175L219.6 172"/>
    <path class="g" d="M239.9 30L239.9 175"/>
    <path class="w t" d="M239.9 175L239.9 172"/>
    <path class="g" d="M254.2 30L254.2 175"/>
    <path class="w t" d="M254.2 175L254.2 172"/>
    <path class="g" d="M265.4 30L265.4 175"/>
    <path class="w t" d="M265.4 175L265.4 172"/>
    <path class="g" d="M274.5 30L274.5 175"/>
    <path class="w t" d="M274.5 175L274.5 172"/>
    <path class="g" d="M282.2 30L282.2 175"/>
    <path class="w t" d="M282.2 175L282.2 172"/>
    <path class="g" d="M288.9 30L288.9 175"/>
    <path class="w t" d="M288.9 175L288.9 172"/>
    <path class="g" d="M294.7 30L294.7 175"/>
    <path class="w t" d="M294.7 175L294.7 172"/>
    <path class="g" d="M334.6 30L334.6 175"/>
    <path class="w t" d="M334.6 175L334.6 172"/>
    <path class="g" d="M354.9 30L354.9 175"/>
    <path class="w t" d="M354.9 175L354.9 172"/>
    <path class="g" d="M369.2 30L369.2 175"/>
    <path class="w t" d="M369.2 175L369.2 172"/>
    <path class="g" d="M380.4 30L380.4 175"/>
    <path class="w t" d="M380.4 175L380.4 172"/>
    <path class="g" d="M389.5 30L389.5 175"/>
    <path class="w t" d="M389.5 175L389.5 172"/>
    <path class="g" d="M397.2 30L397.2 175"/>
    <path class="w t" d="M397.2 175L397.2 172"/>
    <path class="g" d="M403.9 30L403.9 175"/>
    <path class="w t" d="M403.9 175L403.9 172"/>
    <path class="g" d="M409.7 30L409.7 175"/>
    <path class="w t" d="M409.7 175L409.7 172"/>
    <path class="g" d="M449.6 30L449.6 175"/>
    <path class="w t" d="M449.6 175L449.6 172"/>
    <path class="g" d="M469.9 30L469.9 175"/>
    <path class="w t" d="M469.9 175L469.9 172"/>
    <path class="g" d="M484.2 30L484.2 175"/>
    <path class="w t" d="M484.2 175L484.2 172"/>
    <path class="g" d="M495.4 30L495.4 175"/>
    <path class="w t" d="M495.4 175L495.4 172"/>
    <path class="g" d="M504.5 30L504.5 175"/>
    <path class="w t" d="M504.5 175L504.5 172"/>
    <path class="g" d="M512.2 30L512.2 175"/>
    <path class="w t" d="M512.2 175L512.2 172"/>
    <path class="g" d="M518.9 30L518.9 175"/>
    <path class="w t" d="M518.9 175L518.9 172"/>
    <path class="g" d="M524.7 30L524.7 175"/>
    <path class="w t" d="M524.7 175L524.7 172"/>
    <path class="w t" d="M70 175L70 170"/>
    <path class="w t" d="M70 30L70 35"/>
    <path class="g" d="M185 30L185 175"/>
    <path class="w t" d="M185 175L185 170"/>
    <path class="w t" d="M185 30L185 35"/>
    <path class="g" d="M300 30L300 175"/>
    <path class="w t" d="M300 175L300 170"/>
    <path class="w t" d="M300 30L300 35"/>
    <path class="g" d="M415 30L415 175"/>
    <path class="w t" d="M415 175L415 170"/>
    <path class="w t" d="M415 30L415 35"/>
    <path class="w t" d="M530 175L530 170"/>
    <path class="w t" d="M530 30L530 35"/>
    <path class="g" d="M70 148.6L530 148.6"/>
    <path class="w t" d="M70 148.6L75 148.6"/>
    <path class="w t" d="M530 148.6L525 148.6"/>
    <text x="63" y="153.1" text-anchor="end" class="s">0</text>
    <path class="g" d="M70 115.7L530 115.7"/>
    <path class="w t" d="M70 115.7L75 115.7"/>
    <path class="w t" d="M530 115.7L525 115.7"/>
    <text x="63" y="120.2" text-anchor="end" class="s">10</text>
    <path class="g" d="M70 82.7L530 82.7"/>
    <path class="w t" d="M70 82.7L75 82.7"/>
    <path class="w t" d="M530 82.7L525 82.7"/>
    <text x="63" y="87.2" text-anchor="end" class="s">20</text>
    <path class="g" d="M70 49.8L530 49.8"/>
    <path class="w t" d="M70 49.8L75 49.8"/>
    <path class="w t" d="M530 49.8L525 49.8"/>
    <text x="63" y="54.3" text-anchor="end" class="s">30</text>
    <clipPath id="fig-cfa-3-c1"><rect x="70" y="30" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c1)">
    <path class="w" d="M195.1 30L448.1 175"/>
    </g>
    <text x="241.6" y="53.8" class="s">open-loop gain, GBW / <tspan class="i">f</tspan></text>
    <clipPath id="fig-cfa-3-c2"><rect x="70" y="30" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c2)">
    <path class="w k cb" d="M70 148.6L72.1 148.6L74.2 148.6L76.3 148.6L78.4 148.6L80.5 148.6L82.6 148.6L84.7 148.6L86.8 148.6L88.9 148.6L91 148.6L93.1 148.6L95.2 148.6L97.3 148.6L99.4 148.6L101.5 148.6L103.6 148.6L105.7 148.6L107.8 148.6L109.9 148.6L112 148.6L114.1 148.6L116.2 148.6L118.3 148.6L120.4 148.6L122.5 148.6L124.6 148.6L126.7 148.6L128.8 148.6L130.9 148.6L133 148.6L135.1 148.6L137.2 148.6L139.3 148.6L141.4 148.6L143.5 148.6L145.6 148.6L147.7 148.6L149.8 148.6L151.9 148.6L154 148.6L156.1 148.6L158.2 148.6L160.3 148.6L162.4 148.6L164.5 148.6L166.6 148.6L168.7 148.6L170.8 148.6L172.9 148.6L175 148.6L177.1 148.6L179.2 148.6L181.3 148.6L183.4 148.6L185.5 148.6L187.6 148.6L189.7 148.6L191.8 148.6L193.9 148.6L196 148.6L198.1 148.6L200.2 148.6L202.3 148.6L204.4 148.6L206.5 148.6L208.6 148.6L210.7 148.6L212.8 148.6L214.9 148.6L217 148.6L219.1 148.6L221.2 148.6L223.3 148.6L225.4 148.6L227.5 148.6L229.6 148.7L231.7 148.7L233.8 148.7L235.9 148.7L238 148.7L240.1 148.7L242.2 148.7L244.3 148.7L246.4 148.7L248.5 148.7L250.6 148.7L252.7 148.7L254.8 148.7L256.9 148.7L259 148.7L261.1 148.7L263.2 148.7L265.3 148.7L267.4 148.7L269.5 148.7L271.6 148.7L273.7 148.7L275.8 148.7L277.9 148.7L280 148.7L282.1 148.8L284.2 148.8L286.3 148.8L288.4 148.8L290.5 148.8L292.6 148.8L294.7 148.8L296.8 148.8L298.9 148.9L301.1 148.9L303.2 148.9L305.3 148.9L307.4 149L309.5 149L311.6 149L313.7 149L315.8 149.1L317.9 149.1L320 149.2L322.1 149.2L324.2 149.3L326.3 149.3L328.4 149.4L330.5 149.4L332.6 149.5L334.7 149.6L336.8 149.6L338.9 149.7L341 149.8L343.1 149.9L345.2 150L347.3 150.1L349.4 150.3L351.5 150.4L353.6 150.6L355.7 150.7L357.8 150.9L359.9 151.1L362 151.2L364.1 151.5L366.2 151.7L368.3 151.9L370.4 152.2L372.5 152.4L374.6 152.7L376.7 153L378.8 153.4L380.9 153.7L383 154.1L385.1 154.5L387.2 154.9L389.3 155.3L391.4 155.8L393.5 156.3L395.6 156.8L397.7 157.3L399.8 157.9L401.9 158.5L404 159.1L406.1 159.7L408.2 160.4L410.3 161.1L412.4 161.8L414.5 162.5L416.6 163.3L418.7 164.1L420.8 164.9L422.9 165.7L425 166.6L427.1 167.4L429.2 168.3L431.3 169.2L433.4 170.2L435.5 171.1L437.6 172.1L439.7 173L441.8 174L443.9 175L446 176.1L448.1 177.1L450.2 178.1L452.3 179.2L454.4 180.3L456.5 181.3L458.6 182.4L460.7 183.5L462.8 184.6L464.9 185.7L467 186.8L469.1 188L471.2 189.1L473.3 190.2L475.4 191.4L477.5 192.5L479.6 193.7L481.7 194.8L483.8 196L485.9 197.1L488 198.3L490.1 199.5L492.2 200.6L494.3 201.8L496.4 203L498.5 204.2L500.6 205.4L502.7 206.5L504.8 207.7L506.9 208.9L509 210.1L511.1 211.3L513.2 212.5L515.3 213.7L517.4 214.8L519.5 216L521.6 217.2L523.7 218.4L525.8 219.6L527.9 220.8L530 222"/>
    </g>
    <path class="w t d cb m" d="M402.1 162.6L402.1 175"/>
    <circle class="fb" cx="402.1" cy="158.6" r="3.4"/>
    <text x="78" y="143.6" class="s"><tspan class="i">G</tspan> = 1:  −3 dB at 77 MHz</text>
    <clipPath id="fig-cfa-3-c3"><rect x="70" y="30" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c3)">
    <path class="w k cb" d="M70 128.8L72.1 128.8L74.2 128.8L76.3 128.8L78.4 128.8L80.5 128.8L82.6 128.8L84.7 128.8L86.8 128.8L88.9 128.8L91 128.8L93.1 128.8L95.2 128.8L97.3 128.8L99.4 128.8L101.5 128.8L103.6 128.8L105.7 128.8L107.8 128.8L109.9 128.8L112 128.8L114.1 128.8L116.2 128.8L118.3 128.8L120.4 128.8L122.5 128.8L124.6 128.8L126.7 128.8L128.8 128.8L130.9 128.8L133 128.8L135.1 128.8L137.2 128.8L139.3 128.8L141.4 128.8L143.5 128.8L145.6 128.8L147.7 128.8L149.8 128.8L151.9 128.8L154 128.8L156.1 128.8L158.2 128.8L160.3 128.8L162.4 128.8L164.5 128.8L166.6 128.8L168.7 128.8L170.8 128.8L172.9 128.8L175 128.8L177.1 128.8L179.2 128.8L181.3 128.8L183.4 128.8L185.5 128.8L187.6 128.8L189.7 128.8L191.8 128.8L193.9 128.8L196 128.8L198.1 128.8L200.2 128.8L202.3 128.8L204.4 128.8L206.5 128.8L208.6 128.8L210.7 128.8L212.8 128.8L214.9 128.8L217 128.8L219.1 128.8L221.2 128.8L223.3 128.8L225.4 128.8L227.5 128.8L229.6 128.9L231.7 128.9L233.8 128.9L235.9 128.9L238 128.9L240.1 128.9L242.2 128.9L244.3 128.9L246.4 128.9L248.5 128.9L250.6 128.9L252.7 128.9L254.8 129L256.9 129L259 129L261.1 129L263.2 129L265.3 129L267.4 129.1L269.5 129.1L271.6 129.1L273.7 129.1L275.8 129.2L277.9 129.2L280 129.2L282.1 129.3L284.2 129.3L286.3 129.3L288.4 129.4L290.5 129.4L292.6 129.5L294.7 129.6L296.8 129.6L298.9 129.7L301.1 129.8L303.2 129.8L305.3 129.9L307.4 130L309.5 130.1L311.6 130.2L313.7 130.4L315.8 130.5L317.9 130.6L320 130.8L322.1 130.9L324.2 131.1L326.3 131.3L328.4 131.5L330.5 131.7L332.6 132L334.7 132.2L336.8 132.5L338.9 132.7L341 133L343.1 133.4L345.2 133.7L347.3 134.1L349.4 134.4L351.5 134.8L353.6 135.3L355.7 135.7L357.8 136.2L359.9 136.7L362 137.2L364.1 137.8L366.2 138.3L368.3 138.9L370.4 139.6L372.5 140.2L374.6 140.9L376.7 141.6L378.8 142.3L380.9 143.1L383 143.8L385.1 144.6L387.2 145.4L389.3 146.3L391.4 147.1L393.5 148L395.6 148.9L397.7 149.8L399.8 150.8L401.9 151.7L404 152.7L406.1 153.7L408.2 154.7L410.3 155.7L412.4 156.7L414.5 157.8L416.6 158.8L418.7 159.9L420.8 160.9L422.9 162L425 163.1L427.1 164.2L429.2 165.3L431.3 166.4L433.4 167.5L435.5 168.7L437.6 169.8L439.7 170.9L441.8 172.1L443.9 173.2L446 174.4L448.1 175.5L450.2 176.7L452.3 177.9L454.4 179L456.5 180.2L458.6 181.4L460.7 182.5L462.8 183.7L464.9 184.9L467 186.1L469.1 187.3L471.2 188.4L473.3 189.6L475.4 190.8L477.5 192L479.6 193.2L481.7 194.4L483.8 195.6L485.9 196.8L488 198L490.1 199.2L492.2 200.4L494.3 201.6L496.4 202.8L498.5 203.9L500.6 205.1L502.7 206.3L504.8 207.5L506.9 208.7L509 209.9L511.1 211.1L513.2 212.3L515.3 213.5L517.4 214.7L519.5 215.9L521.6 217.1L523.7 218.3L525.8 219.5L527.9 220.7L530 222"/>
    </g>
    <path class="w t d cb m" d="M367.5 142.7L367.5 175"/>
    <circle class="fb" cx="367.5" cy="138.7" r="3.4"/>
    <text x="78" y="123.8" class="s"><tspan class="i">G</tspan> = 2:  −3 dB at 39 MHz</text>
    <clipPath id="fig-cfa-3-c4"><rect x="70" y="30" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c4)">
    <path class="w k cb" d="M70 102.6L72.1 102.6L74.2 102.6L76.3 102.6L78.4 102.6L80.5 102.6L82.6 102.6L84.7 102.6L86.8 102.6L88.9 102.6L91 102.6L93.1 102.6L95.2 102.6L97.3 102.6L99.4 102.6L101.5 102.6L103.6 102.6L105.7 102.6L107.8 102.6L109.9 102.6L112 102.6L114.1 102.6L116.2 102.6L118.3 102.6L120.4 102.6L122.5 102.6L124.6 102.6L126.7 102.6L128.8 102.6L130.9 102.6L133 102.6L135.1 102.6L137.2 102.6L139.3 102.6L141.4 102.6L143.5 102.6L145.6 102.6L147.7 102.6L149.8 102.6L151.9 102.6L154 102.6L156.1 102.6L158.2 102.6L160.3 102.6L162.4 102.6L164.5 102.6L166.6 102.6L168.7 102.6L170.8 102.6L172.9 102.6L175 102.6L177.1 102.6L179.2 102.6L181.3 102.6L183.4 102.6L185.5 102.6L187.6 102.6L189.7 102.6L191.8 102.6L193.9 102.7L196 102.7L198.1 102.7L200.2 102.7L202.3 102.7L204.4 102.7L206.5 102.7L208.6 102.7L210.7 102.7L212.8 102.7L214.9 102.8L217 102.8L219.1 102.8L221.2 102.8L223.3 102.8L225.4 102.9L227.5 102.9L229.6 102.9L231.7 103L233.8 103L235.9 103L238 103.1L240.1 103.1L242.2 103.1L244.3 103.2L246.4 103.3L248.5 103.3L250.6 103.4L252.7 103.4L254.8 103.5L256.9 103.6L259 103.7L261.1 103.8L263.2 103.9L265.3 104L267.4 104.1L269.5 104.2L271.6 104.4L273.7 104.5L275.8 104.7L277.9 104.9L280 105L282.1 105.2L284.2 105.4L286.3 105.7L288.4 105.9L290.5 106.2L292.6 106.5L294.7 106.8L296.8 107.1L298.9 107.4L301.1 107.8L303.2 108.1L305.3 108.5L307.4 109L309.5 109.4L311.6 109.9L313.7 110.4L315.8 110.9L317.9 111.4L320 112L322.1 112.6L324.2 113.2L326.3 113.8L328.4 114.5L330.5 115.2L332.6 115.9L334.7 116.7L336.8 117.4L338.9 118.2L341 119L343.1 119.9L345.2 120.7L347.3 121.6L349.4 122.5L351.5 123.4L353.6 124.3L355.7 125.3L357.8 126.3L359.9 127.2L362 128.2L364.1 129.2L366.2 130.3L368.3 131.3L370.4 132.3L372.5 133.4L374.6 134.5L376.7 135.6L378.8 136.6L380.9 137.7L383 138.8L385.1 140L387.2 141.1L389.3 142.2L391.4 143.3L393.5 144.5L395.6 145.6L397.7 146.8L399.8 147.9L401.9 149.1L404 150.2L406.1 151.4L408.2 152.6L410.3 153.7L412.4 154.9L414.5 156.1L416.6 157.2L418.7 158.4L420.8 159.6L422.9 160.8L425 162L427.1 163.2L429.2 164.3L431.3 165.5L433.4 166.7L435.5 167.9L437.6 169.1L439.7 170.3L441.8 171.5L443.9 172.7L446 173.9L448.1 175.1L450.2 176.3L452.3 177.5L454.4 178.7L456.5 179.9L458.6 181.1L460.7 182.3L462.8 183.5L464.9 184.7L467 185.9L469.1 187.1L471.2 188.3L473.3 189.5L475.4 190.7L477.5 191.9L479.6 193.1L481.7 194.3L483.8 195.5L485.9 196.7L488 197.9L490.1 199.1L492.2 200.3L494.3 201.5L496.4 202.7L498.5 203.9L500.6 205.1L502.7 206.3L504.8 207.5L506.9 208.7L509 209.9L511.1 211.1L513.2 212.3L515.3 213.5L517.4 214.7L519.5 215.9L521.6 217.1L523.7 218.3L525.8 219.5L527.9 220.7L530 221.9"/>
    </g>
    <path class="w t d cb m" d="M321.7 116.5L321.7 175"/>
    <circle class="fb" cx="321.7" cy="112.5" r="3.4"/>
    <text x="78" y="97.6" class="s"><tspan class="i">G</tspan> = 5:  −3 dB at 15 MHz</text>
    <clipPath id="fig-cfa-3-c5"><rect x="70" y="30" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c5)">
    <path class="w k cb" d="M70 82.7L72.1 82.7L74.2 82.7L76.3 82.7L78.4 82.7L80.5 82.7L82.6 82.7L84.7 82.7L86.8 82.7L88.9 82.7L91 82.7L93.1 82.7L95.2 82.7L97.3 82.7L99.4 82.7L101.5 82.7L103.6 82.7L105.7 82.7L107.8 82.7L109.9 82.7L112 82.7L114.1 82.7L116.2 82.7L118.3 82.7L120.4 82.7L122.5 82.7L124.6 82.7L126.7 82.8L128.8 82.8L130.9 82.8L133 82.8L135.1 82.8L137.2 82.8L139.3 82.8L141.4 82.8L143.5 82.8L145.6 82.8L147.7 82.8L149.8 82.8L151.9 82.8L154 82.8L156.1 82.8L158.2 82.8L160.3 82.8L162.4 82.8L164.5 82.8L166.6 82.8L168.7 82.9L170.8 82.9L172.9 82.9L175 82.9L177.1 82.9L179.2 82.9L181.3 82.9L183.4 83L185.5 83L187.6 83L189.7 83L191.8 83L193.9 83.1L196 83.1L198.1 83.1L200.2 83.2L202.3 83.2L204.4 83.2L206.5 83.3L208.6 83.3L210.7 83.4L212.8 83.4L214.9 83.5L217 83.6L219.1 83.6L221.2 83.7L223.3 83.8L225.4 83.9L227.5 84L229.6 84.1L231.7 84.2L233.8 84.3L235.9 84.5L238 84.6L240.1 84.8L242.2 84.9L244.3 85.1L246.4 85.3L248.5 85.5L250.6 85.7L252.7 85.9L254.8 86.2L256.9 86.5L259 86.8L261.1 87.1L263.2 87.4L265.3 87.7L267.4 88.1L269.5 88.5L271.6 88.9L273.7 89.3L275.8 89.8L277.9 90.3L280 90.8L282.1 91.3L284.2 91.8L286.3 92.4L288.4 93L290.5 93.7L292.6 94.3L294.7 95L296.8 95.7L298.9 96.4L301.1 97.2L303.2 98L305.3 98.8L307.4 99.6L309.5 100.4L311.6 101.3L313.7 102.2L315.8 103.1L317.9 104L320 105L322.1 105.9L324.2 106.9L326.3 107.9L328.4 108.9L330.5 109.9L332.6 110.9L334.7 112L336.8 113L338.9 114.1L341 115.2L343.1 116.2L345.2 117.3L347.3 118.4L349.4 119.5L351.5 120.7L353.6 121.8L355.7 122.9L357.8 124L359.9 125.2L362 126.3L364.1 127.5L366.2 128.6L368.3 129.8L370.4 130.9L372.5 132.1L374.6 133.3L376.7 134.4L378.8 135.6L380.9 136.8L383 138L385.1 139.1L387.2 140.3L389.3 141.5L391.4 142.7L393.5 143.9L395.6 145.1L397.7 146.3L399.8 147.4L401.9 148.6L404 149.8L406.1 151L408.2 152.2L410.3 153.4L412.4 154.6L414.5 155.8L416.6 157L418.7 158.2L420.8 159.4L422.9 160.6L425 161.8L427.1 163L429.2 164.2L431.3 165.4L433.4 166.6L435.5 167.8L437.6 169L439.7 170.2L441.8 171.4L443.9 172.6L446 173.8L448.1 175L450.2 176.2L452.3 177.4L454.4 178.6L456.5 179.8L458.6 181L460.7 182.2L462.8 183.4L464.9 184.6L467 185.8L469.1 187L471.2 188.2L473.3 189.4L475.4 190.6L477.5 191.8L479.6 193L481.7 194.2L483.8 195.5L485.9 196.7L488 197.9L490.1 199.1L492.2 200.3L494.3 201.5L496.4 202.7L498.5 203.9L500.6 205.1L502.7 206.3L504.8 207.5L506.9 208.7L509 209.9L511.1 211.1L513.2 212.3L515.3 213.5L517.4 214.7L519.5 215.9L521.6 217.1L523.7 218.3L525.8 219.5L527.9 220.7L530 221.9"/>
    </g>
    <path class="w t d cb m" d="M287.1 96.6L287.1 175"/>
    <circle class="fb" cx="287.1" cy="92.6" r="3.4"/>
    <text x="78" y="77.7" class="s"><tspan class="i">G</tspan> = 10:  −3 dB at 8 MHz</text>
    <rect class="w t" x="70" y="30" width="460" height="145"/>
    <text x="70" y="21" class="h">(a) Voltage feedback</text>
    <text x="32" y="102.5" text-anchor="middle" transform="rotate(-90 32 102.5)">Gain (dB)</text>
    <path class="g" d="M104.6 209L104.6 354"/>
    <path class="w t" d="M104.6 354L104.6 351"/>
    <path class="g" d="M124.9 209L124.9 354"/>
    <path class="w t" d="M124.9 354L124.9 351"/>
    <path class="g" d="M139.2 209L139.2 354"/>
    <path class="w t" d="M139.2 354L139.2 351"/>
    <path class="g" d="M150.4 209L150.4 354"/>
    <path class="w t" d="M150.4 354L150.4 351"/>
    <path class="g" d="M159.5 209L159.5 354"/>
    <path class="w t" d="M159.5 354L159.5 351"/>
    <path class="g" d="M167.2 209L167.2 354"/>
    <path class="w t" d="M167.2 354L167.2 351"/>
    <path class="g" d="M173.9 209L173.9 354"/>
    <path class="w t" d="M173.9 354L173.9 351"/>
    <path class="g" d="M179.7 209L179.7 354"/>
    <path class="w t" d="M179.7 354L179.7 351"/>
    <path class="g" d="M219.6 209L219.6 354"/>
    <path class="w t" d="M219.6 354L219.6 351"/>
    <path class="g" d="M239.9 209L239.9 354"/>
    <path class="w t" d="M239.9 354L239.9 351"/>
    <path class="g" d="M254.2 209L254.2 354"/>
    <path class="w t" d="M254.2 354L254.2 351"/>
    <path class="g" d="M265.4 209L265.4 354"/>
    <path class="w t" d="M265.4 354L265.4 351"/>
    <path class="g" d="M274.5 209L274.5 354"/>
    <path class="w t" d="M274.5 354L274.5 351"/>
    <path class="g" d="M282.2 209L282.2 354"/>
    <path class="w t" d="M282.2 354L282.2 351"/>
    <path class="g" d="M288.9 209L288.9 354"/>
    <path class="w t" d="M288.9 354L288.9 351"/>
    <path class="g" d="M294.7 209L294.7 354"/>
    <path class="w t" d="M294.7 354L294.7 351"/>
    <path class="g" d="M334.6 209L334.6 354"/>
    <path class="w t" d="M334.6 354L334.6 351"/>
    <path class="g" d="M354.9 209L354.9 354"/>
    <path class="w t" d="M354.9 354L354.9 351"/>
    <path class="g" d="M369.2 209L369.2 354"/>
    <path class="w t" d="M369.2 354L369.2 351"/>
    <path class="g" d="M380.4 209L380.4 354"/>
    <path class="w t" d="M380.4 354L380.4 351"/>
    <path class="g" d="M389.5 209L389.5 354"/>
    <path class="w t" d="M389.5 354L389.5 351"/>
    <path class="g" d="M397.2 209L397.2 354"/>
    <path class="w t" d="M397.2 354L397.2 351"/>
    <path class="g" d="M403.9 209L403.9 354"/>
    <path class="w t" d="M403.9 354L403.9 351"/>
    <path class="g" d="M409.7 209L409.7 354"/>
    <path class="w t" d="M409.7 354L409.7 351"/>
    <path class="g" d="M449.6 209L449.6 354"/>
    <path class="w t" d="M449.6 354L449.6 351"/>
    <path class="g" d="M469.9 209L469.9 354"/>
    <path class="w t" d="M469.9 354L469.9 351"/>
    <path class="g" d="M484.2 209L484.2 354"/>
    <path class="w t" d="M484.2 354L484.2 351"/>
    <path class="g" d="M495.4 209L495.4 354"/>
    <path class="w t" d="M495.4 354L495.4 351"/>
    <path class="g" d="M504.5 209L504.5 354"/>
    <path class="w t" d="M504.5 354L504.5 351"/>
    <path class="g" d="M512.2 209L512.2 354"/>
    <path class="w t" d="M512.2 354L512.2 351"/>
    <path class="g" d="M518.9 209L518.9 354"/>
    <path class="w t" d="M518.9 354L518.9 351"/>
    <path class="g" d="M524.7 209L524.7 354"/>
    <path class="w t" d="M524.7 354L524.7 351"/>
    <path class="w t" d="M70 354L70 349"/>
    <path class="w t" d="M70 209L70 214"/>
    <text x="70" y="371" text-anchor="middle" class="s">100 k</text>
    <path class="g" d="M185 209L185 354"/>
    <path class="w t" d="M185 354L185 349"/>
    <path class="w t" d="M185 209L185 214"/>
    <text x="185" y="371" text-anchor="middle" class="s">1 M</text>
    <path class="g" d="M300 209L300 354"/>
    <path class="w t" d="M300 354L300 349"/>
    <path class="w t" d="M300 209L300 214"/>
    <text x="300" y="371" text-anchor="middle" class="s">10 M</text>
    <path class="g" d="M415 209L415 354"/>
    <path class="w t" d="M415 354L415 349"/>
    <path class="w t" d="M415 209L415 214"/>
    <text x="415" y="371" text-anchor="middle" class="s">100 M</text>
    <path class="w t" d="M530 354L530 349"/>
    <path class="w t" d="M530 209L530 214"/>
    <text x="530" y="371" text-anchor="middle" class="s">1 G</text>
    <path class="g" d="M70 327.6L530 327.6"/>
    <path class="w t" d="M70 327.6L75 327.6"/>
    <path class="w t" d="M530 327.6L525 327.6"/>
    <text x="63" y="332.1" text-anchor="end" class="s">0</text>
    <path class="g" d="M70 294.7L530 294.7"/>
    <path class="w t" d="M70 294.7L75 294.7"/>
    <path class="w t" d="M530 294.7L525 294.7"/>
    <text x="63" y="299.2" text-anchor="end" class="s">10</text>
    <path class="g" d="M70 261.7L530 261.7"/>
    <path class="w t" d="M70 261.7L75 261.7"/>
    <path class="w t" d="M530 261.7L525 261.7"/>
    <text x="63" y="266.2" text-anchor="end" class="s">20</text>
    <path class="g" d="M70 228.8L530 228.8"/>
    <path class="w t" d="M70 228.8L75 228.8"/>
    <path class="w t" d="M530 228.8L525 228.8"/>
    <text x="63" y="233.3" text-anchor="end" class="s">30</text>
    <clipPath id="fig-cfa-3-c6"><rect x="70" y="209" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c6)">
    <path class="w t d" d="M195.1 209L448.1 354"/>
    </g>
    <text x="241.6" y="232.8" class="s">GBW / <tspan class="i">f</tspan> line of (a)</text>
    <clipPath id="fig-cfa-3-c7"><rect x="70" y="209" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c7)">
    <path class="w k ca" d="M70 327.6L72.1 327.6L74.2 327.6L76.3 327.6L78.4 327.6L80.5 327.6L82.6 327.6L84.7 327.6L86.8 327.6L88.9 327.6L91 327.6L93.1 327.6L95.2 327.6L97.3 327.6L99.4 327.6L101.5 327.6L103.6 327.6L105.7 327.6L107.8 327.6L109.9 327.6L112 327.6L114.1 327.6L116.2 327.6L118.3 327.6L120.4 327.6L122.5 327.6L124.6 327.6L126.7 327.6L128.8 327.6L130.9 327.6L133 327.6L135.1 327.6L137.2 327.6L139.3 327.6L141.4 327.6L143.5 327.6L145.6 327.6L147.7 327.6L149.8 327.6L151.9 327.6L154 327.6L156.1 327.6L158.2 327.6L160.3 327.6L162.4 327.6L164.5 327.6L166.6 327.6L168.7 327.6L170.8 327.6L172.9 327.6L175 327.6L177.1 327.6L179.2 327.6L181.3 327.6L183.4 327.6L185.5 327.6L187.6 327.6L189.7 327.6L191.8 327.6L193.9 327.6L196 327.6L198.1 327.6L200.2 327.6L202.3 327.6L204.4 327.6L206.5 327.6L208.6 327.6L210.7 327.6L212.8 327.6L214.9 327.6L217 327.6L219.1 327.6L221.2 327.6L223.3 327.6L225.4 327.6L227.5 327.6L229.6 327.7L231.7 327.7L233.8 327.7L235.9 327.7L238 327.7L240.1 327.7L242.2 327.7L244.3 327.7L246.4 327.7L248.5 327.7L250.6 327.7L252.7 327.7L254.8 327.7L256.9 327.7L259 327.7L261.1 327.7L263.2 327.7L265.3 327.7L267.4 327.7L269.5 327.7L271.6 327.7L273.7 327.7L275.8 327.7L277.9 327.7L280 327.7L282.1 327.8L284.2 327.8L286.3 327.8L288.4 327.8L290.5 327.8L292.6 327.8L294.7 327.8L296.8 327.8L298.9 327.9L301.1 327.9L303.2 327.9L305.3 327.9L307.4 328L309.5 328L311.6 328L313.7 328L315.8 328.1L317.9 328.1L320 328.2L322.1 328.2L324.2 328.3L326.3 328.3L328.4 328.4L330.5 328.4L332.6 328.5L334.7 328.6L336.8 328.6L338.9 328.7L341 328.8L343.1 328.9L345.2 329L347.3 329.1L349.4 329.3L351.5 329.4L353.6 329.6L355.7 329.7L357.8 329.9L359.9 330.1L362 330.2L364.1 330.5L366.2 330.7L368.3 330.9L370.4 331.2L372.5 331.4L374.6 331.7L376.7 332L378.8 332.4L380.9 332.7L383 333.1L385.1 333.5L387.2 333.9L389.3 334.3L391.4 334.8L393.5 335.3L395.6 335.8L397.7 336.3L399.8 336.9L401.9 337.5L404 338.1L406.1 338.7L408.2 339.4L410.3 340.1L412.4 340.8L414.5 341.5L416.6 342.3L418.7 343.1L420.8 343.9L422.9 344.7L425 345.6L427.1 346.4L429.2 347.3L431.3 348.2L433.4 349.2L435.5 350.1L437.6 351.1L439.7 352L441.8 353L443.9 354L446 355.1L448.1 356.1L450.2 357.1L452.3 358.2L454.4 359.3L456.5 360.3L458.6 361.4L460.7 362.5L462.8 363.6L464.9 364.7L467 365.8L469.1 367L471.2 368.1L473.3 369.2L475.4 370.4L477.5 371.5L479.6 372.7L481.7 373.8L483.8 375L485.9 376.1L488 377.3L490.1 378.5L492.2 379.6L494.3 380.8L496.4 382L498.5 383.2L500.6 384.4L502.7 385.5L504.8 386.7L506.9 387.9L509 389.1L511.1 390.3L513.2 391.5L515.3 392.7L517.4 393.8L519.5 395L521.6 396.2L523.7 397.4L525.8 398.6L527.9 399.8L530 401"/>
    </g>
    <path class="w t d ca m" d="M402.1 341.6L402.1 354"/>
    <circle class="fa" cx="402.1" cy="337.6" r="3.4"/>
    <text x="78" y="322.6" class="s"><tspan class="i">G</tspan> = 1:  −3 dB at 77 MHz</text>
    <clipPath id="fig-cfa-3-c8"><rect x="70" y="209" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c8)">
    <path class="w k ca" d="M70 307.8L72.1 307.8L74.2 307.8L76.3 307.8L78.4 307.8L80.5 307.8L82.6 307.8L84.7 307.8L86.8 307.8L88.9 307.8L91 307.8L93.1 307.8L95.2 307.8L97.3 307.8L99.4 307.8L101.5 307.8L103.6 307.8L105.7 307.8L107.8 307.8L109.9 307.8L112 307.8L114.1 307.8L116.2 307.8L118.3 307.8L120.4 307.8L122.5 307.8L124.6 307.8L126.7 307.8L128.8 307.8L130.9 307.8L133 307.8L135.1 307.8L137.2 307.8L139.3 307.8L141.4 307.8L143.5 307.8L145.6 307.8L147.7 307.8L149.8 307.8L151.9 307.8L154 307.8L156.1 307.8L158.2 307.8L160.3 307.8L162.4 307.8L164.5 307.8L166.6 307.8L168.7 307.8L170.8 307.8L172.9 307.8L175 307.8L177.1 307.8L179.2 307.8L181.3 307.8L183.4 307.8L185.5 307.8L187.6 307.8L189.7 307.8L191.8 307.8L193.9 307.8L196 307.8L198.1 307.8L200.2 307.8L202.3 307.8L204.4 307.8L206.5 307.8L208.6 307.8L210.7 307.8L212.8 307.8L214.9 307.8L217 307.8L219.1 307.8L221.2 307.8L223.3 307.8L225.4 307.8L227.5 307.8L229.6 307.8L231.7 307.8L233.8 307.8L235.9 307.8L238 307.8L240.1 307.8L242.2 307.8L244.3 307.8L246.4 307.8L248.5 307.8L250.6 307.8L252.7 307.8L254.8 307.8L256.9 307.8L259 307.8L261.1 307.8L263.2 307.9L265.3 307.9L267.4 307.9L269.5 307.9L271.6 307.9L273.7 307.9L275.8 307.9L277.9 307.9L280 307.9L282.1 307.9L284.2 307.9L286.3 307.9L288.4 308L290.5 308L292.6 308L294.7 308L296.8 308L298.9 308L301.1 308.1L303.2 308.1L305.3 308.1L307.4 308.1L309.5 308.2L311.6 308.2L313.7 308.2L315.8 308.3L317.9 308.3L320 308.3L322.1 308.4L324.2 308.4L326.3 308.5L328.4 308.6L330.5 308.6L332.6 308.7L334.7 308.8L336.8 308.9L338.9 309L341 309L343.1 309.2L345.2 309.3L347.3 309.4L349.4 309.5L351.5 309.7L353.6 309.8L355.7 310L357.8 310.2L359.9 310.3L362 310.5L364.1 310.8L366.2 311L368.3 311.3L370.4 311.5L372.5 311.8L374.6 312.1L376.7 312.4L378.8 312.8L380.9 313.1L383 313.5L385.1 313.9L387.2 314.4L389.3 314.8L391.4 315.3L393.5 315.8L395.6 316.3L397.7 316.9L399.8 317.5L401.9 318.1L404 318.7L406.1 319.3L408.2 320L410.3 320.7L412.4 321.5L414.5 322.2L416.6 323L418.7 323.8L420.8 324.6L422.9 325.4L425 326.3L427.1 327.2L429.2 328.1L431.3 329L433.4 330L435.5 330.9L437.6 331.9L439.7 332.9L441.8 333.9L443.9 334.9L446 335.9L448.1 337L450.2 338L452.3 339.1L454.4 340.2L456.5 341.2L458.6 342.3L460.7 343.4L462.8 344.5L464.9 345.6L467 346.8L469.1 347.9L471.2 349L473.3 350.2L475.4 351.3L477.5 352.5L479.6 353.6L481.7 354.8L483.8 355.9L485.9 357.1L488 358.3L490.1 359.4L492.2 360.6L494.3 361.8L496.4 363L498.5 364.1L500.6 365.3L502.7 366.5L504.8 367.7L506.9 368.9L509 370.1L511.1 371.2L513.2 372.4L515.3 373.6L517.4 374.8L519.5 376L521.6 377.2L523.7 378.4L525.8 379.6L527.9 380.8L530 382"/>
    </g>
    <path class="w t d ca m" d="M400.7 321.7L400.7 354"/>
    <circle class="fa" cx="400.7" cy="317.7" r="3.4"/>
    <text x="78" y="302.8" class="s"><tspan class="i">G</tspan> = 2:  −3 dB at 75 MHz</text>
    <clipPath id="fig-cfa-3-c9"><rect x="70" y="209" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c9)">
    <path class="w k ca" d="M70 281.6L72.1 281.6L74.2 281.6L76.3 281.6L78.4 281.6L80.5 281.6L82.6 281.6L84.7 281.6L86.8 281.6L88.9 281.6L91 281.6L93.1 281.6L95.2 281.6L97.3 281.6L99.4 281.6L101.5 281.6L103.6 281.6L105.7 281.6L107.8 281.6L109.9 281.6L112 281.6L114.1 281.6L116.2 281.6L118.3 281.6L120.4 281.6L122.5 281.6L124.6 281.6L126.7 281.6L128.8 281.6L130.9 281.6L133 281.6L135.1 281.6L137.2 281.6L139.3 281.6L141.4 281.6L143.5 281.6L145.6 281.6L147.7 281.6L149.8 281.6L151.9 281.6L154 281.6L156.1 281.6L158.2 281.6L160.3 281.6L162.4 281.6L164.5 281.6L166.6 281.6L168.7 281.6L170.8 281.6L172.9 281.6L175 281.6L177.1 281.6L179.2 281.6L181.3 281.6L183.4 281.6L185.5 281.6L187.6 281.6L189.7 281.6L191.8 281.6L193.9 281.6L196 281.6L198.1 281.6L200.2 281.6L202.3 281.6L204.4 281.6L206.5 281.6L208.6 281.6L210.7 281.6L212.8 281.6L214.9 281.6L217 281.6L219.1 281.6L221.2 281.6L223.3 281.6L225.4 281.6L227.5 281.6L229.6 281.6L231.7 281.6L233.8 281.6L235.9 281.6L238 281.6L240.1 281.6L242.2 281.6L244.3 281.6L246.4 281.6L248.5 281.6L250.6 281.6L252.7 281.6L254.8 281.6L256.9 281.6L259 281.6L261.1 281.6L263.2 281.6L265.3 281.6L267.4 281.6L269.5 281.7L271.6 281.7L273.7 281.7L275.8 281.7L277.9 281.7L280 281.7L282.1 281.7L284.2 281.7L286.3 281.7L288.4 281.8L290.5 281.8L292.6 281.8L294.7 281.8L296.8 281.8L298.9 281.9L301.1 281.9L303.2 281.9L305.3 281.9L307.4 282L309.5 282L311.6 282L313.7 282.1L315.8 282.1L317.9 282.2L320 282.2L322.1 282.3L324.2 282.3L326.3 282.4L328.4 282.5L330.5 282.5L332.6 282.6L334.7 282.7L336.8 282.8L338.9 282.9L341 283L343.1 283.2L345.2 283.3L347.3 283.4L349.4 283.6L351.5 283.7L353.6 283.9L355.7 284.1L357.8 284.3L359.9 284.5L362 284.8L364.1 285L366.2 285.3L368.3 285.6L370.4 285.9L372.5 286.2L374.6 286.5L376.7 286.9L378.8 287.3L380.9 287.7L383 288.1L385.1 288.6L387.2 289L389.3 289.5L391.4 290.1L393.5 290.6L395.6 291.2L397.7 291.8L399.8 292.4L401.9 293.1L404 293.8L406.1 294.5L408.2 295.2L410.3 295.9L412.4 296.7L414.5 297.5L416.6 298.3L418.7 299.2L420.8 300L422.9 300.9L425 301.8L427.1 302.7L429.2 303.7L431.3 304.6L433.4 305.6L435.5 306.6L437.6 307.6L439.7 308.6L441.8 309.6L443.9 310.7L446 311.7L448.1 312.8L450.2 313.9L452.3 314.9L454.4 316L456.5 317.1L458.6 318.2L460.7 319.4L462.8 320.5L464.9 321.6L467 322.7L469.1 323.9L471.2 325L473.3 326.2L475.4 327.3L477.5 328.5L479.6 329.6L481.7 330.8L483.8 332L485.9 333.1L488 334.3L490.1 335.5L492.2 336.7L494.3 337.8L496.4 339L498.5 340.2L500.6 341.4L502.7 342.6L504.8 343.8L506.9 344.9L509 346.1L511.1 347.3L513.2 348.5L515.3 349.7L517.4 350.9L519.5 352.1L521.6 353.3L523.7 354.5L525.8 355.7L527.9 356.9L530 358.1"/>
    </g>
    <path class="w t d ca m" d="M396.6 295.5L396.6 354"/>
    <circle class="fa" cx="396.6" cy="291.5" r="3.4"/>
    <text x="78" y="276.6" class="s"><tspan class="i">G</tspan> = 5:  −3 dB at 69 MHz</text>
    <clipPath id="fig-cfa-3-c10"><rect x="70" y="209" width="460" height="145"/></clipPath>
    <g clip-path="url(#fig-cfa-3-c10)">
    <path class="w k ca" d="M70 261.7L72.1 261.7L74.2 261.7L76.3 261.7L78.4 261.7L80.5 261.7L82.6 261.7L84.7 261.7L86.8 261.7L88.9 261.7L91 261.7L93.1 261.7L95.2 261.7L97.3 261.7L99.4 261.7L101.5 261.7L103.6 261.7L105.7 261.7L107.8 261.7L109.9 261.7L112 261.7L114.1 261.7L116.2 261.7L118.3 261.7L120.4 261.7L122.5 261.7L124.6 261.7L126.7 261.7L128.8 261.7L130.9 261.7L133 261.7L135.1 261.7L137.2 261.7L139.3 261.7L141.4 261.7L143.5 261.7L145.6 261.7L147.7 261.7L149.8 261.7L151.9 261.7L154 261.7L156.1 261.7L158.2 261.7L160.3 261.7L162.4 261.7L164.5 261.7L166.6 261.7L168.7 261.7L170.8 261.7L172.9 261.7L175 261.7L177.1 261.7L179.2 261.7L181.3 261.7L183.4 261.7L185.5 261.7L187.6 261.7L189.7 261.7L191.8 261.7L193.9 261.7L196 261.7L198.1 261.7L200.2 261.7L202.3 261.7L204.4 261.7L206.5 261.7L208.6 261.7L210.7 261.7L212.8 261.7L214.9 261.7L217 261.7L219.1 261.7L221.2 261.7L223.3 261.7L225.4 261.7L227.5 261.7L229.6 261.8L231.7 261.8L233.8 261.8L235.9 261.8L238 261.8L240.1 261.8L242.2 261.8L244.3 261.8L246.4 261.8L248.5 261.8L250.6 261.8L252.7 261.8L254.8 261.8L256.9 261.8L259 261.8L261.1 261.8L263.2 261.8L265.3 261.8L267.4 261.8L269.5 261.8L271.6 261.8L273.7 261.9L275.8 261.9L277.9 261.9L280 261.9L282.1 261.9L284.2 261.9L286.3 261.9L288.4 262L290.5 262L292.6 262L294.7 262L296.8 262.1L298.9 262.1L301.1 262.1L303.2 262.2L305.3 262.2L307.4 262.2L309.5 262.3L311.6 262.3L313.7 262.4L315.8 262.4L317.9 262.5L320 262.6L322.1 262.6L324.2 262.7L326.3 262.8L328.4 262.9L330.5 263L332.6 263.1L334.7 263.2L336.8 263.3L338.9 263.4L341 263.6L343.1 263.7L345.2 263.9L347.3 264.1L349.4 264.2L351.5 264.5L353.6 264.7L355.7 264.9L357.8 265.1L359.9 265.4L362 265.7L364.1 266L366.2 266.3L368.3 266.7L370.4 267L372.5 267.4L374.6 267.8L376.7 268.2L378.8 268.7L380.9 269.2L383 269.7L385.1 270.2L387.2 270.7L389.3 271.3L391.4 271.9L393.5 272.5L395.6 273.2L397.7 273.9L399.8 274.6L401.9 275.3L404 276L406.1 276.8L408.2 277.6L410.3 278.4L412.4 279.3L414.5 280.1L416.6 281L418.7 281.9L420.8 282.8L422.9 283.7L425 284.7L427.1 285.7L429.2 286.7L431.3 287.7L433.4 288.7L435.5 289.7L437.6 290.7L439.7 291.8L441.8 292.9L443.9 293.9L446 295L448.1 296.1L450.2 297.2L452.3 298.3L454.4 299.4L456.5 300.5L458.6 301.7L460.7 302.8L462.8 303.9L464.9 305.1L467 306.2L469.1 307.4L471.2 308.5L473.3 309.7L475.4 310.9L477.5 312L479.6 313.2L481.7 314.4L483.8 315.5L485.9 316.7L488 317.9L490.1 319.1L492.2 320.3L494.3 321.4L496.4 322.6L498.5 323.8L500.6 325L502.7 326.2L504.8 327.4L506.9 328.6L509 329.8L511.1 331L513.2 332.2L515.3 333.4L517.4 334.6L519.5 335.7L521.6 336.9L523.7 338.1L525.8 339.3L527.9 340.5L530 341.7"/>
    </g>
    <path class="w t d ca m" d="M390.5 275.6L390.5 354"/>
    <circle class="fa" cx="390.5" cy="271.6" r="3.4"/>
    <text x="78" y="256.7" class="s"><tspan class="i">G</tspan> = 10:  −3 dB at 61 MHz</text>
    <rect class="w t" x="70" y="209" width="460" height="145"/>
    <text x="70" y="200" class="h">(b) Current feedback</text>
    <text x="32" y="281.5" text-anchor="middle" transform="rotate(-90 32 281.5)">Gain (dB)</text>
    <text x="300" y="392" text-anchor="middle">Frequency (Hz)</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 3.</strong> Gain against frequency, calculated from the single-pole models with the values in the table. Each closed-loop curve is labelled with its gain <em>G</em> and its −3 dB frequency; the dot and the dashed drop line mark that frequency. (a) Voltage feedback. The thin straight line is the amplifier's open-loop gain, GBW / <em>f</em>. No closed-loop curve can rise above it, so each one leaves its flat part where it meets that line: ten times the gain gives a tenth of the bandwidth. (b) Current feedback, on the same axes, with the GBW / <em>f</em> line of (a) repeated dashed for reference. The −3 dB points stay bunched between 61 MHz and 77 MHz, and at gains above 1 the curves run to the right of that line.</figcaption>
</figure>

<figure id="fig-cfa-4">
  <svg class="bf" viewBox="0 0 560 266" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Calculated bandwidth against closed-loop gain for current-feedback and voltage-feedback amplifiers" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="w t" d="M70 212L70 207"/>
    <path class="w t" d="M70 14L70 19"/>
    <text x="70" y="229" text-anchor="middle" class="s">1</text>
    <path class="g" d="M139.2 14L139.2 212"/>
    <path class="w t" d="M139.2 212L139.2 207"/>
    <path class="w t" d="M139.2 14L139.2 19"/>
    <text x="139.2" y="229" text-anchor="middle" class="s">2</text>
    <path class="g" d="M230.8 14L230.8 212"/>
    <path class="w t" d="M230.8 212L230.8 207"/>
    <path class="w t" d="M230.8 14L230.8 19"/>
    <text x="230.8" y="229" text-anchor="middle" class="s">5</text>
    <path class="g" d="M300 14L300 212"/>
    <path class="w t" d="M300 212L300 207"/>
    <path class="w t" d="M300 14L300 19"/>
    <text x="300" y="229" text-anchor="middle" class="s">10</text>
    <path class="g" d="M369.2 14L369.2 212"/>
    <path class="w t" d="M369.2 212L369.2 207"/>
    <path class="w t" d="M369.2 14L369.2 19"/>
    <text x="369.2" y="229" text-anchor="middle" class="s">20</text>
    <path class="g" d="M460.8 14L460.8 212"/>
    <path class="w t" d="M460.8 212L460.8 207"/>
    <path class="w t" d="M460.8 14L460.8 19"/>
    <text x="460.8" y="229" text-anchor="middle" class="s">50</text>
    <path class="w t" d="M530 212L530 207"/>
    <path class="w t" d="M530 14L530 19"/>
    <text x="530" y="229" text-anchor="middle" class="s">100</text>
    <path class="g" d="M70 206L530 206"/>
    <path class="w t" d="M70 206L73 206"/>
    <path class="g" d="M70 200.9L530 200.9"/>
    <path class="w t" d="M70 200.9L73 200.9"/>
    <path class="g" d="M70 196.5L530 196.5"/>
    <path class="w t" d="M70 196.5L73 196.5"/>
    <path class="g" d="M70 192.6L530 192.6"/>
    <path class="w t" d="M70 192.6L73 192.6"/>
    <path class="g" d="M70 166.2L530 166.2"/>
    <path class="w t" d="M70 166.2L73 166.2"/>
    <path class="g" d="M70 152.8L530 152.8"/>
    <path class="w t" d="M70 152.8L73 152.8"/>
    <path class="g" d="M70 143.3L530 143.3"/>
    <path class="w t" d="M70 143.3L73 143.3"/>
    <path class="g" d="M70 135.9L530 135.9"/>
    <path class="w t" d="M70 135.9L73 135.9"/>
    <path class="g" d="M70 129.9L530 129.9"/>
    <path class="w t" d="M70 129.9L73 129.9"/>
    <path class="g" d="M70 124.8L530 124.8"/>
    <path class="w t" d="M70 124.8L73 124.8"/>
    <path class="g" d="M70 120.4L530 120.4"/>
    <path class="w t" d="M70 120.4L73 120.4"/>
    <path class="g" d="M70 116.5L530 116.5"/>
    <path class="w t" d="M70 116.5L73 116.5"/>
    <path class="g" d="M70 90.1L530 90.1"/>
    <path class="w t" d="M70 90.1L73 90.1"/>
    <path class="g" d="M70 76.7L530 76.7"/>
    <path class="w t" d="M70 76.7L73 76.7"/>
    <path class="g" d="M70 67.2L530 67.2"/>
    <path class="w t" d="M70 67.2L73 67.2"/>
    <path class="g" d="M70 59.8L530 59.8"/>
    <path class="w t" d="M70 59.8L73 59.8"/>
    <path class="g" d="M70 53.8L530 53.8"/>
    <path class="w t" d="M70 53.8L73 53.8"/>
    <path class="g" d="M70 48.7L530 48.7"/>
    <path class="w t" d="M70 48.7L73 48.7"/>
    <path class="g" d="M70 44.3L530 44.3"/>
    <path class="w t" d="M70 44.3L73 44.3"/>
    <path class="g" d="M70 40.4L530 40.4"/>
    <path class="w t" d="M70 40.4L73 40.4"/>
    <path class="g" d="M70 189.1L530 189.1"/>
    <path class="w t" d="M70 189.1L75 189.1"/>
    <path class="w t" d="M530 189.1L525 189.1"/>
    <text x="63" y="193.6" text-anchor="end" class="s">1</text>
    <path class="g" d="M70 113L530 113"/>
    <path class="w t" d="M70 113L75 113"/>
    <path class="w t" d="M530 113L525 113"/>
    <text x="63" y="117.5" text-anchor="end" class="s">10</text>
    <path class="g" d="M70 36.9L530 36.9"/>
    <path class="w t" d="M70 36.9L75 36.9"/>
    <path class="w t" d="M530 36.9L525 36.9"/>
    <text x="63" y="41.4" text-anchor="end" class="s">100</text>
    <clipPath id="fig-cfa-4-c1"><rect x="70" y="14" width="460" height="198"/></clipPath>
    <g clip-path="url(#fig-cfa-4-c1)">
    <path class="w k cb" d="M70 45.4L75.8 47.4L81.6 49.3L87.5 51.2L93.3 53.1L99.1 55.1L104.9 57L110.8 58.9L116.6 60.8L122.4 62.8L128.2 64.7L134.1 66.6L139.9 68.5L145.7 70.5L151.5 72.4L157.3 74.3L163.2 76.3L169 78.2L174.8 80.1L180.6 82L186.5 84L192.3 85.9L198.1 87.8L203.9 89.7L209.7 91.7L215.6 93.6L221.4 95.5L227.2 97.4L233 99.4L238.9 101.3L244.7 103.2L250.5 105.2L256.3 107.1L262.2 109L268 110.9L273.8 112.9L279.6 114.8L285.4 116.7L291.3 118.6L297.1 120.6L302.9 122.5L308.7 124.4L314.6 126.3L320.4 128.3L326.2 130.2L332 132.1L337.8 134L343.7 136L349.5 137.9L355.3 139.8L361.1 141.8L367 143.7L372.8 145.6L378.6 147.5L384.4 149.5L390.3 151.4L396.1 153.3L401.9 155.2L407.7 157.2L413.5 159.1L419.4 161L425.2 162.9L431 164.9L436.8 166.8L442.7 168.7L448.5 170.6L454.3 172.6L460.1 174.5L465.9 176.4L471.8 178.4L477.6 180.3L483.4 182.2L489.2 184.1L495.1 186.1L500.9 188L506.7 189.9L512.5 191.8L518.4 193.8L524.2 195.7L530 197.6"/>
    </g>
    <clipPath id="fig-cfa-4-c2"><rect x="70" y="14" width="460" height="198"/></clipPath>
    <g clip-path="url(#fig-cfa-4-c2)">
    <path class="w k ca" d="M70 45.4L75.8 45.5L81.6 45.6L87.5 45.6L93.3 45.7L99.1 45.8L104.9 45.8L110.8 45.9L116.6 46L122.4 46.1L128.2 46.2L134.1 46.3L139.9 46.4L145.7 46.5L151.5 46.6L157.3 46.8L163.2 46.9L169 47L174.8 47.2L180.6 47.3L186.5 47.5L192.3 47.7L198.1 47.8L203.9 48L209.7 48.2L215.6 48.5L221.4 48.7L227.2 48.9L233 49.2L238.9 49.4L244.7 49.7L250.5 50L256.3 50.3L262.2 50.6L268 51L273.8 51.3L279.6 51.7L285.4 52.1L291.3 52.5L297.1 52.9L302.9 53.4L308.7 53.8L314.6 54.3L320.4 54.8L326.2 55.3L332 55.9L337.8 56.5L343.7 57.1L349.5 57.7L355.3 58.3L361.1 59L367 59.7L372.8 60.4L378.6 61.2L384.4 62L390.3 62.8L396.1 63.6L401.9 64.5L407.7 65.4L413.5 66.3L419.4 67.2L425.2 68.2L431 69.2L436.8 70.2L442.7 71.3L448.5 72.4L454.3 73.5L460.1 74.6L465.9 75.8L471.8 77L477.6 78.2L483.4 79.4L489.2 80.7L495.1 82L500.9 83.3L506.7 84.7L512.5 86L518.4 87.4L524.2 88.8L530 90.3"/>
    </g>
    <circle class="fa" cx="70" cy="45.4" r="4"/>
    <text x="78" y="35.4" class="fa s h">77</text>
    <rect class="fb" x="135.2" y="64.3" width="8" height="8"/>
    <text x="147.2" y="62.3" class="fb s h">39</text>
    <circle class="fa" cx="139.2" cy="46.4" r="4"/>
    <text x="139.2" y="36.4" text-anchor="middle" class="fa s h">75</text>
    <rect class="fb" x="226.8" y="94.6" width="8" height="8"/>
    <text x="238.8" y="92.6" class="fb s h">15</text>
    <circle class="fa" cx="230.8" cy="49.1" r="4"/>
    <text x="230.8" y="39.1" text-anchor="middle" class="fa s h">69</text>
    <rect class="fb" x="296" y="117.5" width="8" height="8"/>
    <text x="308" y="115.5" class="fb s h">8</text>
    <circle class="fa" cx="300" cy="53.1" r="4"/>
    <text x="300" y="43.1" text-anchor="middle" class="fa s h">61</text>
    <text x="378.8" y="49.2" class="fa">Current feedback</text>
    <text x="374.1" y="132" class="fb">Voltage feedback</text>
    <rect class="w t" x="70" y="14" width="460" height="198"/>
    <text x="300" y="250" text-anchor="middle">Closed-loop gain <tspan class="i">G</tspan></text>
    <text x="32" y="113" text-anchor="middle" transform="rotate(-90 32 113)">−3 dB bandwidth (MHz)</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 4.</strong> Bandwidth against gain from the two formulas, with <em>R</em><sub>f</sub> = 1 kΩ, <em>C</em> = 2 pF and <em>r</em><sub>n</sub> = 30 Ω. Markers are the rows of the table. Beyond the table the same formulas are extended to a gain of 100, where the <em>r</em><sub>n</sub>·<em>G</em> term starts to pull the current-feedback curve down. Calculated, not measured.</figcaption>
</figure>

At a gain of 10 the CFA still has most of its bandwidth, while the VFA has a tenth of it.

## Has the limit really been broken?

Partly. The gain-bandwidth product is a property of one particular structure, a voltage amplifier with a dominant pole, not a law of nature. A CFA steps outside that structure, so its gain-bandwidth product is no longer constant and rises with gain.

It does not give unlimited bandwidth. The r<sub>n</sub>·G term grows with gain, so at high enough gain the bandwidth starts to fall as 1/G again. Parasitic poles in the current mirrors and buffers, and stray capacitance at the inverting input, set a ceiling of their own.

## A bonus: slew rate

In a simple VFA the current available to charge the compensation capacitor is capped by the input stage's bias current, which limits the slew rate. A CFA's input stage works in class AB: a large input step produces a large error current, so the internal node charges faster when there is further to go. This is why CFAs are common in video and line-driver circuits.

## Design insights

### Rf is the compensation knob

The loop gain is Z(s) / (Rf + r<sub>n</sub>·G). In other words, the feedback resistor sets where the loop crosses unity, which sets both bandwidth and phase margin. Lower Rf buys bandwidth and costs stability, eventually giving overshoot and ringing. Higher Rf does the reverse [[1]](#references).

### Trim Rf as the gain rises

Since bandwidth depends on Rf + r<sub>n</sub>·G, you can hold it constant by reducing Rf as G goes up. With the numbers above, keeping the unity-gain total of 1030 Ω at a gain of 10 means

<p class="eq">R<sub>f</sub> = 1030 − 10 × 30 = 730 Ω</p>

and Rg = Rf / 9 ≈ 81 Ω. Treat this as a starting point. Real parts have extra poles that the simple model leaves out, so the data sheet values and a bench measurement come first [[1]](#references).

### Keep capacitance off the inverting input

Stray capacitance from In− to ground, or across Rf, lowers the feedback impedance at high frequency. That is the same as shrinking Rf just where phase margin is scarce, so the response peaks or oscillates. A couple of picofarads can be enough, which makes board layout part of the circuit design [[1]](#references). In practice: short traces at In−, no ground plane directly under that node, and good supply decoupling.

### Never short the output to In−

The familiar unity-gain buffer with a wire for feedback will oscillate. A CFA buffer still needs the recommended Rf [[2]](#references).

### An integrator needs a series resistor

A capacitor alone in the feedback path looks like a short at high frequency. Putting the recommended resistance in series with it keeps the loop stable, at the price of a high-frequency zero in the integrator response [[2]](#references).

## What you give up

- **Poorer DC precision.** The two inputs are not a matched differential pair, so offset voltage and bias current are usually worse, and common-mode rejection is lower.
- **More current noise** at the inverting input.

## Summary

Use a voltage-feedback amplifier for precision at low frequency, where offset, matching and noise matter most. Reach for current feedback when you need wide bandwidth and fast edges at more than unity gain. The idea worth keeping is broader than one part: a limit that looks fundamental is sometimes a property of the architecture.

## References

[1] R. Mancini, "Current Feedback Amplifier Analysis and Compensation," Texas Instruments application report SLOA021A.

[2] J. Austin, "Current Feedback Amplifiers: Review, Stability Analysis, and Applications," Texas Instruments application bulletin SBOA081, 2000.

Further reading: S. Franco, *Design with Operational Amplifiers and Analog Integrated Circuits*, McGraw-Hill.
