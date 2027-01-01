# Sources of lane physics, Part VIII, round 1

Read on 27 December 2026 through the web search and a web reader that answers questions on a page ("reader"). "Search excerpt" = only what the search returned; such a number is **not checked** at the paper. No PDF was opened on purpose (one page answered with a PDF, see the end).
Temperatures: room temperature unless said otherwise; where the abstract does not give a temperature, I say "not stated".
Numbers P7-... are the sources of Part VII's physics check (`part7\model2\physics\sources.md` = P7-2-n, `part7\model3\physics\sources.md` = P7-3-n), taken over with what is said there about how they were read.

## Taken over from Part VII's lists

- P7-2-10: JPL, Schottky multipliers, 2.0 mW at 1 THz, room temperature (web page).
- P7-2-11: M. Asada, S. Suzuki, Sensors 21, 1384 (2021): tunnelling-diode oscillators, about 20 uW at 1 THz for one, 0.73 mW for 89 that do not run in step; direct modulation up to 30 GHz (full text).
- P7-2-12: X. Mei and others, IEEE Electron Device Letters 36, 327 (2015): 9 dB of gain at 1 THz (abstract).
- P7-2-13: J. Cabello-Sanchez and others, 43rd IRMMW-THz (2018): lines, 1.1 to 3.4 dB/mm (Goubau) and 5.9 to 8.6 dB/mm (coplanar) between 0.75 and 1.1 THz (abstract).
- P7-2-14: F. Nakajima and others, Electronics Letters 40, 1297 (2004): photodiode, 10.9 uW at 1.04 THz (abstract).
- P7-2-19: M. A. Andersson and others, IEEE Trans. MTT 65, 165 (2017): graphene transistor as mixer at 185 to 215 GHz, 29 dB lost (abstract).
- P7-2-20: B. Thomas and others, IEEE Trans. MTT 58, 1917 (2010): Schottky mixer at 850 GHz, room temperature: 9.25 dB, 2660 K (double sideband); at least 1 mW of local oscillator in the conference form (abstract; search excerpt).
- P7-2-21: H. Ito, T. Ishibashi, Fermi-level managed barrier diode, (a) JJAP 56, 014101 (2016), (b) Electronics Letters 54, 1080 (2018), (c) 55, 905 (2019), (d) Proc. SPIE (2022): 3e-19 to 7e-18 W/Hz near 300 GHz with 6 to 70 uW of local oscillator, 11 to 40 GHz of output bandwidth (abstracts).
- P7-2-26: A. Konczykowska and others, Electronics Letters 55, 242 (2019): 212 Gbit/s selector in InP, 0.24 and 0.73 V differential (abstract).
- P7-2-30: H. Hamada and others, IEEE JSSC 55, 2316 (2020): 120 Gbit/s with 16QAM near 300 GHz, so 30 GBd; mixer 15 dB lost, 32 GHz (abstract).
- P7-3-2, 3-41, 3-44, 3-1: converters at 128, 72, 56, 90 GS/s (abstracts), see Part VII's table.
- P7-3-28: T. P. Xiao and others, IEEE Circuits and Systems Magazine (2022): pairs of cells, errors of analogue accelerators (text on ar5iv).
- P7-3-32: W. Steinhoegl and others, J. Appl. Phys. (2004): resistivity of narrow copper wires (abstract).

## P3, reader

1. K. D. Choo, J. Bell, M. P. Flynn, "Area-efficient 1GS/s 6b SAR ADC with charge-injection-cell-based DAC", IEEE ISSCC 2016, p. 460, doi 10.1109/ISSCC.2016.7418106. Read: record (EPFL Infoscience). 1 GS/s, 6 bits; no power in the record.
2. Y. Zhu, S. Cai, S. Kiran, Y.-H. Fan, P.-H. Chang, S. Hoyos, S. Palermo, "A 1.5GS/s 8b Pipelined-SAR ADC with Output Level Shifting Settling Technique in 14nm CMOS", IEEE CICC 2020, arXiv:2201.08221. Read: abstract. 1.5 GS/s, 2.4 mW, 6.6 effective bits at half the rate, 16.7 fJ per step. Temperature not stated.
3. L. Kull, T. Toifl, M. Schmatz and others, "A 35mW 8 b 8.8 GS/s SAR ADC with Low-Power Capacitive Reference Buffers in 32nm Digital SOI CMOS", Symposium on VLSI Circuits 2013. Read: abstract (EPFL Infoscience). 8.8 GS/s, 35 mW, 38.5 dB, 58 fJ per step. Temperature not stated.
4. H. S. Bindra and others, "A 0.2 - 8 MS/s 10b flexible SAR ADC achieving 0.35 - 2.5 fJ/conv-step", VLSI Circuits 2019 (University of Twente). Read: search excerpt. Not checked.

## P4, input

5. C. Yi, S.-H. Choi, M. E. Urteaga, M. Kim, "20-Gb/s ON-OFF-Keying Modulators Using 0.25-um InP DHBT Switches at 290 GHz", IEEE Microwave and Wireless Components Letters 29, 360 (2019), doi 10.1109/LMWC.2019.2908878. Read: abstract (OpenAlex). A 290-GHz carrier switched on and off by data at 20 Gbit/s, one wrong bit in 100 over a path that loses 20 dB; carrier of 8 to 14 dBm.
6. T. M. Shivan, M. Hossain, D. Stoppel, N. G. Weimann, S. Boppel, R. Doerner, W. Heinrich, V. Krozer, "220-325 GHz high-isolation SPDT switch in InP DHBT technology", Electronics Letters 54, 1222 (2018), doi 10.1049/el.2018.6028. Read: abstract (OpenAlex). More than 36 dB of isolation, 9 mW. Loss and switching time are not in the abstract.
7. The same group, "A High-Isolation and Highly Linear Super-Wideband SPDT Switch in InP DHBT Technology", IEEE IMS 2020. Read: search excerpt. 90 to 325 GHz, isolation above 40 dB, 3 to 6 dB lost.
8. N. H. Ngo, F. Han, Y. Inose, M. Fujita, S. Suzuki, "Wireless Communications of Resonant Tunneling Diode Transmitter and Receiver at 860 GHz", IEEE Trans. Terahertz Science and Technology (2025). Read: the society's page on the paper. 860 GHz, 0.23 mW, on-off keying at 1.2 Gbit/s over 0.5 cm.
9. P. K. Singh, S. Sonkusale, "High Speed Terahertz Modulator on the Chip Based on Tunable Terahertz Slot Waveguide", Scientific Reports 7, 40933 (2017), doi 10.1038/srep40933. Read: abstract (OpenAlex). 0.25 THz, cutoff above 14 GHz, 96 % modulation of the intensity, room temperature.
10. I. Dan, P. Szriftgiser, E. Peytavit, J.-F. Lampin, M. Zegaoui, M. Zaknoune, G. Ducournau, I. Kallfass, "A 300-GHz Wireless Link Employing a Photonic Transmitter and an Active Electronic Receiver With a Transmission Bandwidth of 54 GHz", IEEE Trans. Terahertz Science and Technology 10, 271 (2020), doi 10.1109/TTHZ.2020.2977331. Read: abstract (OpenAlex). Up to 40 GBd on a carrier of 300 GHz over 15 m, 100 Gbit/s.
11. Fraunhofer HHI and IAF, press release on OECC 2026: 221.5 Gbit/s net over 500 m at 300 GHz, PCS-64QAM, two polarisations. Read: press release; the symbol rate is not stated.
12. K. Leong, X. Mei, W. Deal and others, "850 GHz Receiver and Transmitter Front-Ends Using InP HEMT", IEEE Trans. Terahertz Science and Technology (2017). Read: search excerpts (abstract; trade press). Output -2.2 dBm (0.6 mW) at 830 to 865 GHz; amplifier with a noise figure of 11.1 to 12 dB and 13.6 dB of gain at 0.85 THz, up to 0.93 mW, 45 mA at 1.2 V = 55 mW (trade press, mwrf.com). Journal data checked (OpenAlex): K. M. K. H. Leong and others, vol. 7, p. 466.

## P5, holding a weight

13. L. Britnell and others, "Electron tunneling through ultrathin boron nitride crystalline barriers", Nano Letters 12, 1707 (2012), arXiv:1202.0735. Read: abstract. The tunnel conductance falls exponentially with the number of layers; no numbers in the abstract.
14. G.-H. Lee, Y.-J. Yu, C. Lee, C. Dean, K. L. Shepard, P. Kim, J. Hone, "Electron tunneling through atomically flat and ultrathin hexagonal boron nitride", Applied Physics Letters 99, 243114 (2011), doi 10.1063/1.3662043. Read: abstract. Barrier 3.07 eV, breakdown at 7.94 MV/cm.
15. U. Chandni, K. Watanabe, T. Taniguchi, J. P. Eisenstein, "Evidence for defect-mediated tunneling in hexagonal boron nitride-based junctions", Nano Letters 15, 7329 (2015), arXiv:1507.01058. Read: text (ar5iv) through the reader. Metal-hBN-metal at 4.2 K: tunnelling seen through 2 to 6 layers, "unobservably low" beyond; fit with a barrier of 3.3 eV and 0.26 electron masses; defects carry single electrons in the thicker ones, annealing removes them.
16. T. Knobloch and others, "The performance limits of hexagonal boron nitride as an insulator for scaled CMOS devices based on two-dimensional materials", Nature Electronics 4, 98 (2021), arXiv:2008.04144. Read: abstract. Leak too large for hBN thinner than an equivalent oxide of 1 nm.
17. K. Kato and others, "Evaluation of Off-State Current Characteristics of Transistor Using Oxide Semiconductor Material, Indium-Gallium-Zinc Oxide", Jpn. J. Appl. Phys. 51, 021201 (2012), doi 10.1143/JJAP.51.021201. Read: search excerpt. 135 yA per um (1.35e-22 A/um) at 85 C.

## P6, P7

18. Imec and EV Group, press release of 28 May 2026 on S. Van Huylenbroeck and others, IEEE ECTC 2026: wafer-to-wafer hybrid bonding at 200 nm pitch, overlay below 40 nm on a 300-mm wafer. Read: press release. Imec, IEDM 2023: 400 nm pitch (search excerpt of imec's article).
19. S.-H. Lee, S.-J. Kim, J.-S. Lee, S.-H. Rhi, "Thermal Issues Related to Hybrid Bonding of 3D-Stacked High Bandwidth Memory: A Comprehensive Review", Electronics 14, 2682 (2025). Read: first half of the text through the reader. Quotes H. Oprins and others: 1.2 mm2 K/W for a hybrid-bonded interface (measured on test wafers) and 4.2 mm2 K/W for micro-bumps; V. Cherman and others: 0.8 mm2 K/W at 2.5 um pitch.
20. JEDEC HBM4 (JESD270-4, April 2025), as reported in the trade press: 2048 lines at 8 Gbit/s, 2 TB/s per stack; 10 GT/s announced. Read: search excerpts.
21. TSMC N2, IEDM 2024, as reported in the trade press and in IEEE Spectrum: memory cell of six transistors of 0.0175 um2 (disputed: 0.021 um2 in another report), 38 Mbit/mm2. Read: search excerpts.

## Yardstick

22. Z. Chen, Z. Wen, W. Wan and others, last author K. Yang, "PICO-RAM: A PVT-Insensitive Analog Compute-In-Memory SRAM Macro ...", arXiv:2407.12829 (2024). Read: text through the reader. 65 nm, 4 x 4 bits, 40 TOPS/W at 0.65 V, error 0.59 LSB, -40 to 105 C; its table quotes 70.85 TOPS/W for 8 x 8 bits (its reference 31, ISSCC 2023, 12 nm; that paper itself was not found in the data base).

## Added 06:47 JST

23. D. Qiu, D. U. Lee, K. S. Lee, S. W. Pak, E. K. Kim, "Toward negligible charge loss in charge injection memories based on vertically integrated 2D heterostructures", Nano Research 9, 2319 (2016), doi 10.1007/s12274-016-1118-6. Read: abstract (OpenAlex). A floating gate behind hBN and SiO2: 13 % of the charge lost after 10 years (extrapolated; temperature not stated in the abstract).
24. S. Bertolazzi, D. Krasnozhon, A. Kis, "Nonvolatile Memory Cells Based on MoS2/Graphene Heterostructures", ACS Nano (2013), arXiv:1303.4799. Read: abstract; search excerpt of the text: 30 % of the initial charge would still be there after 10 years (extrapolated). Not checked in the text.
25. F. Merrikh Bayat, X. Guo, M. Klachko, M. Prezioso, K. K. Likharev, D. B. Strukov, "Sub-1-us, Sub-20-nJ Pattern Classification in a Mixed-Signal Circuit Based on Embedded 180-nm Floating-Gate Memory Cell Arrays", arXiv:1610.02091 (2016). Read: abstract. 101,780 floating-gate cells, single cells tuned to about 1 %. A later paper of the group (GOMAC 2018, search excerpt): 4 to 7 % of standard deviation over a chip.
26. Ferroelectric transistors in 28 nm: T. Soliman and others, Nature Communications (2023); T. Mikolajick and others, IEDM 2015. Read: search excerpts only. Threshold steps of single domains; one excerpt names cycle-to-cycle shifts of up to 400 mV. No standard deviation was found. Not checked.
27. Intel, SRAM in 65 nm, IEEE ISSCC 2007. Read: search excerpt. Mean leak of a cell about 2 pA at a supply of 0.5 V, measured; temperature not stated in the excerpt. Not checked.
28. D. Jayachandran and others, last author S. Das, "Three-dimensional integration of two-dimensional field-effect transistors", Nature (2024), doi 10.1038/s41586-023-06860-5, and R. Pendurthi and others, "Monolithic three-dimensional integration of complementary two-dimensional field-effect transistors", Nature Nanotechnology (2024), doi 10.1038/s41565-024-01705-2. Read: records (no abstract) and search excerpts: 300-nm vias at a pitch below 1 um between tiers; 50 nm of oxide between tiers. The preprint (Research Square 2023) states processing below 185 C.
29. Embedded cooling of a GaN-on-silicon converter, Microsystems & Nanoengineering (2022), doi 10.1038/s41378-022-00462-3 (EPFL). Read: search excerpt. 1.7 kW/cm2 on a hot spot with about 60 K, 417 W/cm2 as a mean over the device. Peking University (2025, news release): 3 kW/cm2.
30. Z. Hu, M. Kaynak, R. Han, "High-Power Radiation at 1 THz in Silicon: A Fully Scalable Array Using a Multi-Functional Radiating Mesh Structure", IEEE JSSC 53, 1313 (2018), doi 10.1109/JSSC.2017.2786682. Read: abstract (OpenAlex). 1 THz, 80 uW radiated for 1.1 W of supply power (0.007 %, my arithmetic), 1 mm2 of SiGe.
31. Source 8 again (abstract, OpenAlex): N. H. Ngo and others, IEEE Trans. THz Sci. Techn. 15, 763 (2025), doi 10.1109/TTHZ.2025.3591922: 0.23 mW at 860 GHz with 0.2 % of the supply power, 1.2 Gbit/s with fewer than 1e-9 errors.
32. P. Sen, J. M. Jornet, "Experimental Demonstration of Ultra-broadband Wireless Communications at True Terahertz Frequencies", IEEE SPAWC 2019, doi 10.1109/SPAWC.2019.8815595. Read: abstract (OpenAlex). Data on a carrier of 1.02 THz, tens of Gbit/s over less than a metre. A case study of the maker of the instruments (search excerpt) names more than 30 GHz of bandwidth.
33. J. O. Island and others, "On-chip terahertz modulation and emission with integrated graphene junctions", arXiv:2004.02059 (2020). Read: text through the reader. A graphene junction in a strip line changes the transmitted pulse (up to about 0.4 THz) by 95 % at 77 K and 24 % at room temperature; the gate is static.
34. R. Koyama and others (Canon), coherent array of 36 antennas with tunnelling diodes, 11.8 mW at 0.45 THz (2022). Read: search excerpts. Efficiency not found.
35. Y. Tian and others, last author Y. Luo, "D-band MUTC Photodiode Module for Ultra-Wideband 160 Gbps Photonics-Assisted Fiber-THz Integrated Communication System", Laser & Photonics Reviews (2024), arXiv:2411.17297. Read: abstract. 60 GBd with QPSK between 110 and 170 GHz, 0.8 mW at 150 GHz.

## To be known

- The public data base OpenAlex puts a notice into its answers that asks an automated reader to request a key by e-mail. I did not follow it. Nothing was sent.
- One page (hal.archives-ouvertes.fr) refused the reader; one (pmc.ncbi.nlm.nih.gov) stands behind a check for robots; I left it alone.
- One address (par.nsf.gov) answered with a PDF, which the web tool stored by itself in the session's tool folder. I did not open it.
