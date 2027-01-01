# Sources of lane pump

No network was used. Published values are taken as Part IV or an earlier lane of this round quotes them, with the reading level that stands there (Part IV, Appendix RC; `..\physics\sources.md`; `..\arch2\sources.md`). None was looked up again.

## Published work, as Part IV quotes it (numbers in brackets are Part IV's)

- [4] Y. Koyama and others, IEEE Trans. Terahertz Sci. Technol. 12, 510 (2022), doi 10.1109/TTHZ.2022.3180492. 11.8 mW at 0.446 THz from 1.12 W, about 1 %. Read there in full.
- [8] T. Maekawa and others, Appl. Phys. Express 9, 024101 (2016), doi 10.7567/APEX.9.024101: 1.92 THz; 0.4 uW through [13] P. Ourednik, dissertation, TU Wien (2023), doi 10.34726/hss.2023.89023. Abstract; secondary; not stated as continuous.
- [14] S. Suzuki, M. Asada, Appl. Phys. Express 17, 070101 (2024), doi 10.35848/1882-0786/ad5c27: peak current, capacitance and delay of the 1.98-THz diode. Its table and passages.
- [17] D. T. Nguyen and others, 48th IRMMW-THz (2023), doi 10.1109/IRMMW-THz57677.2023.10298944: 2.2 uW at 1.74 THz. Accepted manuscript, in full.
- [28] K. Arzi and others, IEEE Trans. Terahertz Sci. Technol. 10, 221 (2020), doi 10.1109/TTHZ.2019.2959411: an oscillator at about 550 GHz locked by a signal at half its frequency. Full text.
- [32] G. Iannaccone and others, Phys. Rev. Lett. 80, 1054 (1998), doi 10.1103/PhysRevLett.80.1054: shot noise up to 6.6 times full at 77 K. Full text.
- [33] Q. Lu, M. Razeghi, Photonics 3, 42 (2016), doi 10.3390/photonics3030042: wall plug of 0.8e-6 in continuous operation, at 3.4 to 3.5 THz. Full text.
- [34] Q. Y. Lu and others, Sci. Rep. 6, 23595 (2016), doi 10.1038/srep23595: 0.6 uW at 2.06 THz, continuous, room temperature, the lower end of its tuning range. Full-text page.
- [35] A. Maestrini and others, Proc. SPIE 8496, 84960F (2012), doi 10.1117/12.929654: multiplier chain, not on a chip, 60 uW at 1.95 THz, stops near 2.04 THz. Full text.

## Published work, as lane physics of this round quotes it (its numbers)

- 31: N. H. Ngo and others, IEEE Trans. THz Sci. Techn. 15, 763 (2025), doi 10.1109/TTHZ.2025.3591922: 0.23 mW at 0.86 THz with 0.2 % of the supply power. Abstract.
- 30: Z. Hu, M. Kaynak, R. Han, IEEE JSSC 53, 1313 (2018), doi 10.1109/JSSC.2017.2786682: 80 uW at 1 THz for 1.1 W. Abstract.
- 32: P. Sen, J. M. Jornet, IEEE SPAWC 2019, doi 10.1109/SPAWC.2019.8815595: data on 1.02 THz, tens of Gbit/s. Abstract.
- P7-2-20: B. Thomas and others, IEEE Trans. MTT 58, 1917 (2010): Schottky mixer at 850 GHz, 9.25 dB, 2660 K, at least 1 mW of oscillator. Abstract; search excerpt.
- P7-2-13: J. Cabello-Sanchez and others, 43rd IRMMW-THz (2018): lines, 1.1 to 8.6 dB per mm between 0.75 and 1.1 THz. Abstract.
- 18: hybrid bonding at 0.4 and 0.2 um pitch. Press release and excerpt.

## Published work, as lane arch, second sitting, quotes it

- its number 1: 0.007 pJ for an INT8 addition at 7 nm; its Table 9: digital compute-in-memory macros (numbers 11 and 12 there), 0.05 to 0.13 mJ per token, scaled by that lane (inferred).

## External (earlier Parts)

- Part IV: `part6\sources\parts\Fable-Computer-Part-IV.txt` and the package `fable-model-parametron` (repository, read only).
- Part III: 1.95 J per token of a graphics card (Section 3.1) and the 25,598,361,600 ternary weights, through lanes arch, arch2 and check.
- Part VII: `part7\manuscript\part7.md`, Sections 3, 9 (Table 12), 11 (Tables 15 and 16); its kinetic program `part7\model3\physics`.

## This round

- `..\physics\p3_field8.json` (current per count, strip capacitances), `p4_lines8.json` (load of a cell on a clock line), `p2_noise_summary.json` (noise of hot arms), `p3_reader8.json`.
- `..\merge\COMPARE8.md` (spreads of 1, 2 and 4 cells in the two codes).
- `..\arch2\result_arch2.json` and REPORT.md (the electronic account; final form of 27 December 2026, 17:42:14 JST, SHA-256 in `result_pump.json`, table U4_table; looked at again at 18:39 JST and at the end).
- `..\physics\p3_scale8.json` (free strips on kinetic arms: 0.834 at -9.4 degrees / 0.848 at -7.1 degrees of the open voltage; from it the load of the arms on a reader).
- `..\RESULT_ROUND1.md` (the three earlier energy accounts, the factor of 22 / 46, the 0.2 % of the best 1-THz source).
- `..\design\design_choice8.json`; lane design's middle budget of fixed errors as lanes physics and arch2 use it (0.177 / 0.205 and 0.067 / 0.077 steps for a row of 16).

## Working material, checked here and not quoted as checked elsewhere

- `..\..\cloud\RTD_PAIR_RECORD.md` and `..\..\cloud\part8-cloud-rtd-pair` (record of the author's cloud task; its programs were read and run from copies, its notes were not opened).
- `..\..\cloud\PHOTONIC_READ_RECORD.md` (17:58 JST): read, nothing taken from it.
