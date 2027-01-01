# For the paper: light as the third reader (lane photon)

Arithmetic on published devices; nothing is built. Two values with a stroke: 0.85 / 0.40 ps. One tap of 4 cells, less than one wrong read per token, arms trimmed, weights held; the arms' clock is paid for at the published 1-THz source (0.2 %). Light: from ideal flashes to two lasers 1 THz apart, laser 18 %.

| | electronics of published parts | Part IV's pumped pair | light, measured modulator (130 V µm) | light, best of its class (40 V µm) |
|---|---|---|---|---|
| slots per read | 6 / 12 | 4 / 8 | 170 to 670 / 370 to 1,500 | 20 to 80 / 44 to 180 |
| at the device, pJ | 2.1 / 2.5 | 0.71 / 1.3 | 31 to 120 / 68 to 270 | 5.3 to 15 / 8.5 to 33 |
| from the supply, pJ | 132 / 263 | 0.71 / 1.3 (a) | 450 to 1,800 / 980 to 3,900 | 55 to 210 / 120 to 470 |
| with the clock, J per token | 7.0 / 14.3 | 0.21 / 0.65 (a) | 33 to 130 / 88 to 350 | 4.1 to 16 / 11 to 42 |
| published | mixer, 0.2 % source, converter | no such pair found | the modulator, not at 1 THz | one number |
| missing | all of it on a chip | pair, diode, pump source | slot on the strip, light in step with the clock | the same; its loss |

(a) Pump source without loss; with the published kind 450 / 1,400 J.

## Three sentences

1. With the measured modulator light is too weak by 280 to 8,300 times in one slot; a read long enough costs 5 to 24 times the electronic one.
2. The best value named for its class only draws level with electronics; the graphics card's 1.95 J asks for 8 to 27 V µm, which nobody has shown.
3. Light could carry decided reads for 0.018 to 0.77 J per token, but the adders sit within 19 µm, where wires cost 4.6 × 10⁻⁴ J.

## Claims

Source `result_photon.json`; key in the last column.

| claim | label | key |
|---|---|---|
| light: slots, pJ, J per token | design arithmetic, one program, on published devices | tables.V3_light, tables.V3_three_readers |
| electronic reader | design arithmetic (lane arch) | `arch2\result_arch2.json`: M3_versions |
| pumped pair | design arithmetic on in-model numbers (lane pump) | `pump\u4_table3.json`: versions |
| too weak in one slot | design arithmetic | V3.one_slot |
| V µm needed | design arithmetic | V3.wanted |
| 130 and 40 V µm, 0.5 dB per µm, 3 fF, 8 dBm | published work, full text read | `sources.md` 1 |
| decided reads, wires | design arithmetic on published links | tables.V4 |
| laser 18 %; links of 0.12 and 5 pJ per bit; wire 0.19 | published work | `sources.md` 7, 9, 10 |
| source 0.2 % | published work | `physics\sources.md` 31 |
| no such pair found | lane pump, Part IV | `pump\REPORT.md`, U5 |
| 1.95 J | external | Part III, 3.1 |

Not to be claimed: that light reads the arms; that 1.6 to 2 fJ per bit is a link; that a law forbids light here.
