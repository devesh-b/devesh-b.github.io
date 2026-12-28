---
layout: post
title: "Where a SAR ADC spends its energy"
date: 2026-11-18
description: "How a successive-approximation ADC works, why it suits slow low-power sensor interfaces, and how capacitor switching schemes, redundancy and comparator choice cut the energy per conversion."
tags: [analog, circuits, ADC]
---

The successive-approximation register (SAR) ADC is the default converter for slow, low-power sensor interfaces. Signals such as an ECG, at roughly 0.01 Hz to 250 Hz and 0.5 mV to 4 mV [[2]](#references), need only moderate speed and resolution, typically below 100 kS/s and around 10 bits or less [[1]](#references). A SAR converter delivers that with very little hardware: a capacitor array, one comparator and some logic, none of which has to draw static current.

This post explains how the conversion works and then looks at where the energy goes, using two published low-power designs [[1]](#references) [[2]](#references).

## A binary search with capacitors

A SAR ADC finds the input voltage the way you would find a word in a dictionary: by halving the search range at each step. It samples the input, compares it with half the reference, keeps or drops that half, then tries a quarter, an eighth, and so on. Each comparison produces one bit, most significant first.

<figure id="fig-sar-1">
  <svg class="bf" viewBox="0 0 560 266" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Four-bit successive approximation of an input at 0.6 of the reference" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="w t" d="M96 186L101 186"/>
    <path class="w t" d="M526 186L521 186"/>
    <text x="89" y="190.5" text-anchor="end" class="s">0</text>
    <path class="g" d="M96 143L526 143"/>
    <path class="w t" d="M96 143L101 143"/>
    <path class="w t" d="M526 143L521 143"/>
    <text x="89" y="147.5" text-anchor="end" class="s">0.25</text>
    <path class="g" d="M96 100L526 100"/>
    <path class="w t" d="M96 100L101 100"/>
    <path class="w t" d="M526 100L521 100"/>
    <text x="89" y="104.5" text-anchor="end" class="s">0.5</text>
    <path class="g" d="M96 57L526 57"/>
    <path class="w t" d="M96 57L101 57"/>
    <path class="w t" d="M526 57L521 57"/>
    <text x="89" y="61.5" text-anchor="end" class="s">0.75</text>
    <path class="w t" d="M96 14L101 14"/>
    <path class="w t" d="M526 14L521 14"/>
    <text x="89" y="18.5" text-anchor="end" class="s">1</text>
    <rect class="fa lt" x="96.5" y="14" width="106.5" height="172"/>
    <rect class="fa lt" x="204" y="14" width="106.5" height="86"/>
    <rect class="fa lt" x="311.5" y="57" width="106.5" height="43"/>
    <rect class="fa lt" x="419" y="78.5" width="106.5" height="21.5"/>
    <path class="g" d="M203.5 14L203.5 186"/>
    <path class="g" d="M311 14L311 186"/>
    <path class="g" d="M418.5 14L418.5 186"/>
    <path class="w cb d" d="M96 82.8L526 82.8"/>
    <text x="104.6" y="75.8" class="fb"><tspan class="i">V</tspan><tspan class="u" dy="3.5">in</tspan><tspan dy="-3.5"> = 0.6 </tspan><tspan class="i">V</tspan><tspan class="u" dy="3.5">ref</tspan></text>
    <clipPath id="fig-sar-1-c1"><rect x="96" y="14" width="430" height="172"/></clipPath>
    <g clip-path="url(#fig-sar-1-c1)">
    <path class="w k ca" d="M96 100L203.5 100L203.5 57L311 57L311 78.5L418.5 78.5L418.5 89.2L526 89.2"/>
    </g>
    <text x="257.2" y="49" text-anchor="middle" class="fa">DAC level</text>
    <rect class="w t" x="96" y="14" width="430" height="172"/>
    <text x="46" y="100" text-anchor="middle" transform="rotate(-90 46 100)"><tspan class="i">V</tspan><tspan class="u" dy="3.5">DAC</tspan><tspan dy="-3.5"> / </tspan><tspan class="i">V</tspan><tspan class="u" dy="3.5">ref</tspan></text>
    <text x="88" y="206" text-anchor="end" class="s">Comparison</text>
    <text x="149.8" y="206" text-anchor="middle">1</text>
    <text x="257.2" y="206" text-anchor="middle">2</text>
    <text x="364.8" y="206" text-anchor="middle">3</text>
    <text x="472.2" y="206" text-anchor="middle">4</text>
    <text x="88" y="226" text-anchor="end" class="s">Trial level</text>
    <text x="149.8" y="226" text-anchor="middle">1/2</text>
    <text x="257.2" y="226" text-anchor="middle">3/4</text>
    <text x="364.8" y="226" text-anchor="middle">5/8</text>
    <text x="472.2" y="226" text-anchor="middle">9/16</text>
    <text x="88" y="246" text-anchor="end" class="s">Bit</text>
    <text x="149.8" y="246" text-anchor="middle" class="h">1</text>
    <text x="257.2" y="246" text-anchor="middle" class="h">0</text>
    <text x="364.8" y="246" text-anchor="middle" class="h">0</text>
    <text x="472.2" y="246" text-anchor="middle" class="h">1</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 1.</strong> A 4-bit conversion of <em>V</em><sub>in</sub> = 0.6 <em>V</em><sub>ref</sub>. Each comparison tests the middle of the remaining search range (shaded) and halves it. The bit is 1 when the trial level is below the input. Result: 1001, or 9/16 of full scale.</figcaption>
</figure>

The trial voltages come from a capacitive DAC, an array of capacitors with binary-weighted values. In the common top-plate-sampling arrangement the input is sampled onto the top plates of the whole array, and the logic then switches the bottom plates between reference levels. Charge redistributes, the top-plate voltage moves by a binary-weighted step, and the comparator looks at the result. The same capacitors therefore act as sample-and-hold, DAC and subtractor.

<figure id="fig-sar-2">
  <svg class="bf" viewBox="0 0 560 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Simplified differential SAR ADC with a switched capacitor array, comparator and logic" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="w" d="M95 138L425 138"/>
    <circle class="f" cx="150" cy="138" r="2.6"/>
    <path class="w" d="M150 138L150 116"/>
    <path class="w" d="M141 116L159 116"/>
    <path class="w" d="M141 110L159 110"/>
    <path class="w" d="M150 110L150 88"/>
    <circle class="w" cx="150" cy="85" r="3"/>
    <circle class="w" cx="140" cy="62" r="3"/>
    <circle class="w" cx="160" cy="62" r="3"/>
    <path class="w" d="M148.5 82.2L140.8 64.6"/>
    <path class="w" d="M140 59L140 30"/>
    <circle class="f" cx="140" cy="30" r="2.6"/>
    <path class="w" d="M160 59L160 46"/>
    <circle class="f" cx="160" cy="46" r="2.6"/>
    <text x="164" y="113.5">4<tspan class="i">C</tspan></text>
    <circle class="f" cx="215" cy="138" r="2.6"/>
    <path class="w" d="M215 138L215 116"/>
    <path class="w" d="M206 116L224 116"/>
    <path class="w" d="M206 110L224 110"/>
    <path class="w" d="M215 110L215 88"/>
    <circle class="w" cx="215" cy="85" r="3"/>
    <circle class="w" cx="205" cy="62" r="3"/>
    <circle class="w" cx="225" cy="62" r="3"/>
    <path class="w" d="M213.5 82.2L205.8 64.6"/>
    <path class="w" d="M205 59L205 30"/>
    <circle class="f" cx="205" cy="30" r="2.6"/>
    <path class="w" d="M225 59L225 46"/>
    <circle class="f" cx="225" cy="46" r="2.6"/>
    <text x="229" y="113.5">2<tspan class="i">C</tspan></text>
    <circle class="f" cx="280" cy="138" r="2.6"/>
    <path class="w" d="M280 138L280 116"/>
    <path class="w" d="M271 116L289 116"/>
    <path class="w" d="M271 110L289 110"/>
    <path class="w" d="M280 110L280 88"/>
    <circle class="w" cx="280" cy="85" r="3"/>
    <circle class="w" cx="270" cy="62" r="3"/>
    <circle class="w" cx="290" cy="62" r="3"/>
    <path class="w" d="M278.5 82.2L270.8 64.6"/>
    <path class="w" d="M270 59L270 30"/>
    <circle class="f" cx="270" cy="30" r="2.6"/>
    <path class="w" d="M290 59L290 46"/>
    <circle class="f" cx="290" cy="46" r="2.6"/>
    <text x="294" y="113.5"><tspan class="i">C</tspan></text>
    <circle class="f" cx="345" cy="138" r="2.6"/>
    <path class="w" d="M345 138L345 116"/>
    <path class="w" d="M336 116L354 116"/>
    <path class="w" d="M336 110L354 110"/>
    <path class="w" d="M345 110L345 88"/>
    <circle class="w" cx="345" cy="85" r="3"/>
    <circle class="w" cx="335" cy="62" r="3"/>
    <circle class="w" cx="355" cy="62" r="3"/>
    <path class="w" d="M343.5 82.2L335.8 64.6"/>
    <path class="w" d="M335 59L335 30"/>
    <circle class="f" cx="335" cy="30" r="2.6"/>
    <path class="w" d="M355 59L355 46"/>
    <circle class="f" cx="355" cy="46" r="2.6"/>
    <text x="359" y="113.5"><tspan class="i">C</tspan></text>
    <path class="w" d="M128 30L349 30"/>
    <text x="122" y="34.5" text-anchor="end"><tspan class="i">V</tspan><tspan class="u" dy="3.5">ref</tspan></text>
    <path class="w" d="M146 46L385 46"/>
    <path class="w" d="M376 46L394 46"/>
    <path class="w" d="M379 50L391 50"/>
    <path class="w" d="M382 54L388 54"/>
    <circle class="w" cx="42" cy="138" r="3"/>
    <g transform="translate(70 138) rotate(0)">
    <circle class="w" cx="-10" cy="0" r="2.6"/>
    <circle class="w" cx="10" cy="0" r="2.6"/>
    <path class="w" d="M-7.7 -1.3L9 -9"/>
    </g>
    <path class="w" d="M45 138L57.4 138"/>
    <path class="w" d="M82.6 138L95 138"/>
    <path class="w" d="M95 162L425 162"/>
    <circle class="f" cx="150" cy="162" r="2.6"/>
    <path class="w" d="M150 162L150 184"/>
    <path class="w" d="M141 184L159 184"/>
    <path class="w" d="M141 190L159 190"/>
    <path class="w" d="M150 190L150 212"/>
    <circle class="w" cx="150" cy="215" r="3"/>
    <circle class="w" cx="140" cy="238" r="3"/>
    <circle class="w" cx="160" cy="238" r="3"/>
    <path class="w" d="M148.5 217.8L140.8 235.4"/>
    <path class="w" d="M140 241L140 270"/>
    <circle class="f" cx="140" cy="270" r="2.6"/>
    <path class="w" d="M160 241L160 254"/>
    <circle class="f" cx="160" cy="254" r="2.6"/>
    <text x="164" y="195.5">4<tspan class="i">C</tspan></text>
    <circle class="f" cx="215" cy="162" r="2.6"/>
    <path class="w" d="M215 162L215 184"/>
    <path class="w" d="M206 184L224 184"/>
    <path class="w" d="M206 190L224 190"/>
    <path class="w" d="M215 190L215 212"/>
    <circle class="w" cx="215" cy="215" r="3"/>
    <circle class="w" cx="205" cy="238" r="3"/>
    <circle class="w" cx="225" cy="238" r="3"/>
    <path class="w" d="M213.5 217.8L205.8 235.4"/>
    <path class="w" d="M205 241L205 270"/>
    <circle class="f" cx="205" cy="270" r="2.6"/>
    <path class="w" d="M225 241L225 254"/>
    <circle class="f" cx="225" cy="254" r="2.6"/>
    <text x="229" y="195.5">2<tspan class="i">C</tspan></text>
    <circle class="f" cx="280" cy="162" r="2.6"/>
    <path class="w" d="M280 162L280 184"/>
    <path class="w" d="M271 184L289 184"/>
    <path class="w" d="M271 190L289 190"/>
    <path class="w" d="M280 190L280 212"/>
    <circle class="w" cx="280" cy="215" r="3"/>
    <circle class="w" cx="270" cy="238" r="3"/>
    <circle class="w" cx="290" cy="238" r="3"/>
    <path class="w" d="M278.5 217.8L270.8 235.4"/>
    <path class="w" d="M270 241L270 270"/>
    <circle class="f" cx="270" cy="270" r="2.6"/>
    <path class="w" d="M290 241L290 254"/>
    <circle class="f" cx="290" cy="254" r="2.6"/>
    <text x="294" y="195.5"><tspan class="i">C</tspan></text>
    <circle class="f" cx="345" cy="162" r="2.6"/>
    <path class="w" d="M345 162L345 184"/>
    <path class="w" d="M336 184L354 184"/>
    <path class="w" d="M336 190L354 190"/>
    <path class="w" d="M345 190L345 212"/>
    <circle class="w" cx="345" cy="215" r="3"/>
    <circle class="w" cx="335" cy="238" r="3"/>
    <circle class="w" cx="355" cy="238" r="3"/>
    <path class="w" d="M343.5 217.8L335.8 235.4"/>
    <path class="w" d="M335 241L335 270"/>
    <circle class="f" cx="335" cy="270" r="2.6"/>
    <path class="w" d="M355 241L355 254"/>
    <circle class="f" cx="355" cy="254" r="2.6"/>
    <text x="359" y="195.5"><tspan class="i">C</tspan></text>
    <path class="w" d="M128 270L349 270"/>
    <text x="122" y="274.5" text-anchor="end"><tspan class="i">V</tspan><tspan class="u" dy="3.5">ref</tspan></text>
    <path class="w" d="M146 254L385 254"/>
    <path class="w" d="M376 254L394 254"/>
    <path class="w" d="M379 258L391 258"/>
    <path class="w" d="M382 262L388 262"/>
    <circle class="w" cx="42" cy="162" r="3"/>
    <g transform="translate(70 162) rotate(0)">
    <circle class="w" cx="-10" cy="0" r="2.6"/>
    <circle class="w" cx="10" cy="0" r="2.6"/>
    <path class="w" d="M-7.7 -1.3L9 -9"/>
    </g>
    <path class="w" d="M45 162L57.4 162"/>
    <path class="w" d="M82.6 162L95 162"/>
    <text x="34" y="140" text-anchor="end"><tspan class="i">V</tspan><tspan class="u" dy="3.5">ip</tspan></text>
    <text x="34" y="171" text-anchor="end"><tspan class="i">V</tspan><tspan class="u" dy="3.5">in</tspan></text>
    <text x="70" y="122" text-anchor="middle">φ<tspan class="u" dy="3.5">s</tspan></text>
    <text x="70" y="184" text-anchor="middle">φ<tspan class="u" dy="3.5">s</tspan></text>
    <path class="w" d="M425 124L469 150L425 176Z"/>
    <text x="431" y="142.5" class="s">+</text>
    <text x="431" y="166.5" class="s">−</text>
    <path class="w" d="M469 150L490 150"/>
    <rect class="w" x="490" y="128" width="60" height="44" rx="3"/>
    <text x="520" y="147" text-anchor="middle" class="s">SAR</text>
    <text x="520" y="163" text-anchor="middle" class="s">logic</text>
    <path class="w" d="M538 172L538 196"/>
    <path class="f" d="M538 203L535.3 196.6L540.7 196.6Z"/>
    <text x="538" y="219" text-anchor="middle"><tspan class="i">D</tspan><tspan class="u" dy="3.5">out</tspan></text>
    <path class="w t d" d="M505 128V74H380"/>
    <path class="f" d="M373 74L378.5 71.7L378.5 76.3Z"/>
    <path class="w t d" d="M505 172V226H380"/>
    <path class="f" d="M373 226L378.5 223.7L378.5 228.3Z"/>
    <text x="440" y="67" text-anchor="middle" class="s">switch control</text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 2.</strong> Simplified differential SAR ADC with top-plate sampling, drawn for 4 bits. The sampling switches (φ<sub>s</sub>) put the input directly on the top plates. After each comparison the logic moves bottom plates between <em>V</em><sub>ref</sub> and ground, and the comparator sees the new difference. The capacitor sizes are for a scheme that takes its first decision before any capacitor is switched.</figcaption>
</figure>

A common yardstick for the result is the Walden figure of merit: power divided by (2^ENOB × sample rate), in joules per conversion step, where ENOB is the effective number of bits obtained from the measured signal-to-noise-and-distortion ratio. Lower is better.

## Where the energy goes

There are three consumers: the capacitive DAC, the comparator and the logic. The balance depends on the design. For a 0.18 µm, 1 V, 400 nW converter, Cheong and colleagues measured 52% in the comparator, about 26% in the capacitor array and 23% in the logic [[1]](#references). In general the logic benefits most from process scaling and the DAC share grows with resolution, since every extra bit doubles the array [[2]](#references).

### The DAC: how you switch matters

Every time a capacitor's bottom plate is switched, charge is drawn from the reference. The total depends on the order and direction of the switching, not just on the final code, and that leaves a lot of room for cleverness. For a 10-bit converter, Hu and colleagues tabulate the average switching energy of several published schemes in units of C·Vref², where C is the unit capacitor [[2]](#references):

<figure id="fig-sar-3">
  <svg class="bf" viewBox="0 0 560 196" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Average DAC switching energy of four switching schemes for a 10-bit SAR ADC" style="width:100%;max-width:640px;height:auto;display:block;margin:0 auto;overflow:visible">
    <style>.bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}.bf text{fill:currentColor;stroke:none}.bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}.bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}.bf .f{fill:currentColor;stroke:none}.bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}.bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}.bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}.bf .lt{fill-opacity:.16}.bf .m{opacity:.72}.bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}@media (max-width:560px){.bf{font-size:15px}}</style>
    <path class="w t" d="M172 144L172 139"/>
    <text x="172" y="161" text-anchor="middle" class="s">0</text>
    <path class="g" d="M285.3 10L285.3 144"/>
    <path class="w t" d="M285.3 144L285.3 139"/>
    <text x="285.3" y="161" text-anchor="middle" class="s">500</text>
    <path class="g" d="M398.7 10L398.7 144"/>
    <path class="w t" d="M398.7 144L398.7 139"/>
    <text x="398.7" y="161" text-anchor="middle" class="s">1000</text>
    <path class="w t" d="M512 144L512 139"/>
    <text x="512" y="161" text-anchor="middle" class="s">1500</text>
    <text x="164" y="34.5" text-anchor="end">Conventional</text>
    <rect class="fa" x="172" y="21.5" width="309" height="17"/>
    <text x="473" y="34.5" text-anchor="end" class="s h" style="fill:var(--color-base-100)">1363.3</text>
    <text x="164" y="66" text-anchor="end">Monotonic</text>
    <rect class="fa" x="172" y="53" width="57.9" height="17"/>
    <text x="236.9" y="66" class="s">255.5  (−81%)</text>
    <text x="164" y="97.5" text-anchor="end"><tspan class="i">V</tspan><tspan class="u" dy="3.5">cm</tspan><tspan dy="-3.5">-based</tspan></text>
    <rect class="fa" x="172" y="84.5" width="38.6" height="17"/>
    <text x="217.6" y="97.5" class="s">170.2  (−88%)</text>
    <text x="164" y="129" text-anchor="end">Capacitor-splitting [2]</text>
    <rect class="fb" x="172" y="116" width="19.3" height="17"/>
    <text x="198.3" y="129" class="s">85.1  (−94%)</text>
    <path class="w t" d="M172 10L172 144"/>
    <path class="w t" d="M172 144L512 144"/>
    <text x="342" y="184" text-anchor="middle">Average switching energy (<tspan class="i">C</tspan>·<tspan class="i">V</tspan><tspan class="u" dy="3.5">ref</tspan><tspan class="u" dy="-8.5">2</tspan><tspan dy="5">)</tspan></text>
  </svg>
  <figcaption style="text-align:left"><strong>Fig. 3.</strong> Average DAC switching energy for a 10-bit SAR ADC, in units of <em>C</em>·<em>V</em><sub>ref</sub><sup>2</sup>, with the saving against conventional switching. Data from Table 2 of [2].</figcaption>
</figure>

The savings are large, but each scheme pays for them somewhere else:

- **Monotonic switching** samples on the top plate and then only ever steps capacitors in one direction, downward. The catch is that the comparator's input common-mode level slides during the conversion, by up to 512 LSB in the 10-bit case, and the comparator must stay accurate across that range.
- **Vcm-based switching** adds a third reference level at mid-supply. The common-mode level stays fixed, but the accuracy of the converter now depends strongly on the accuracy of that extra level, and each capacitor needs a three-way switch.
- **Capacitor-splitting**, the scheme proposed in [[2]](#references), splits the array so that the mid-level is only used for the last bits. It gives up a little energy against the most aggressive schemes (some reach about 64 C·Vref²) in exchange for a common-mode shift of one LSB and low sensitivity to the mid-level.

Cheong's design uses a related tri-level scheme and makes the mid-level without a buffer: after each decision the remaining capacitor pairs settle at Vref/2 by charge redistribution, so no power-hungry third reference is needed [[1]](#references).

### Redundancy: allowing early mistakes

In a plain binary search, a wrong early decision can never be recovered, so the DAC must settle fully before every comparison. Slow settling costs either time or driver power. A redundant SAR uses step sizes slightly smaller than binary and adds extra steps, so that later steps overlap earlier ones and can correct them. The design in [[1]](#references) resolves 10 bits with weights of 238, 125, 68, 37, 20, 11, 5, 4, 2 and 1, a pattern found by iterative simulation to minimise the settling time per step. The same overlap absorbs the small offset caused by an imperfect mid-level, so one technique covers for the weakness of the other.

### The comparator

The comparator is fired once per bit. Dynamic comparators draw current only when clocked, so their energy scales with the sample rate. The converter in [[1]](#references) goes a step further with a time-domain comparator: each input sets the delay of a chain of voltage-controlled delay cells, and a phase detector decides which clock edge arrives first. It has no static current and works at a low supply voltage, although in that design it is still the largest consumer.

## Two data points

| | Cheong 2011 [[1]](#references) | Hu 2023 [[2]](#references) |
|---|---|---|
| Process, supply | 0.18 µm, 1 V | 0.18 µm, 1 V |
| Resolution | 10 bit (redundant) | 10 bit |
| Sample rate | 80 kS/s | 200 kS/s |
| SNDR | 50 dB (ENOB 8) | 61.77 dB |
| Power | 400 nW | 4.45 µW |
| Evidence | Measured silicon | Simulation |

The first column gives 400 nW / (2⁸ × 80 kS/s) ≈ 19.5 fJ per conversion step, the figure quoted in the paper's title. The second column comes from simulation only, so it shows what the switching scheme can do rather than what a fabricated chip achieved. A fabricated chip also has to contend with parasitics, noise and mismatch that a simulation may not fully capture.

## Summary

A SAR ADC is cheap in energy because it has few parts and none of them idles. What remains is spent switching capacitors, firing the comparator and clocking the logic. Switching schemes cut the first by an order of magnitude at the cost of common-mode movement or an extra reference; redundancy relaxes settling and forgives small errors; dynamic and time-domain comparators remove static current. Each choice interacts with the others, and that is where the design work is.

---

## References {#references}

[1] J. H. Cheong, K. L. Chan, P. B. Khannur, K. T. Tiew and M. Je, "A 400-nW 19.5-fJ/Conversion-Step 8-ENOB 80-kS/s SAR ADC in 0.18-µm CMOS," *IEEE Transactions on Circuits and Systems II: Express Briefs*, vol. 58, no. 7, pp. 407–411, July 2011. DOI: [10.1109/TCSII.2011.2158255](https://doi.org/10.1109/TCSII.2011.2158255)

[2] Y. Hu, Q. Huang, B. Tang, C. Chen, L. Hu, E. Yu, B. Li and Z. Wu, "A Low-Power SAR ADC with Capacitor-Splitting Energy-Efficient Switching Scheme for Wearable Biosensor Applications," *Micromachines*, vol. 14, no. 12, 2244, 2023. DOI: [10.3390/mi14122244](https://doi.org/10.3390/mi14122244)
