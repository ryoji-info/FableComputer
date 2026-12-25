# Sources of the physics check, round 3

Read on 24 December 2026. "Abstract (OpenAlex)" = the record of the paper in the public data base OpenAlex, which holds the authors, the journal data and the abstract; I saw the abstract through the web reader, which put it into its own words. "Search excerpt" = only what a search engine returned; such a number is **not checked** at the paper. No PDF was opened (the web reader stores PDFs by itself, and rule 1 forbids to keep files). Round 2's list (`..\..\model2\physics\sources.md`) stays valid for what is taken over from there; its numbers are named R2-1, R2-2 and so on in `REPORT.md`.

## Converters and comparators at 35 to 260 gigasamples per second (P3)

1. L. Kull, T. Toifl, M. Schmatz, P. A. Francese, C. Menolfi, M. Braendli, M. Kossel, T. Morf, T. M. Andersen, Y. Leblebici, "A 90GS/s 8b 667mW 64x interleaved SAR ADC in 32nm digital SOI CMOS", IEEE International Solid-State Circuits Conference (2014), p. 378, doi 10.1109/ISSCC.2014.6757477. Read: abstract (OpenAlex) and search excerpts. Used: 90 GS/s with 667 mW; ratio of signal to noise and distortion 36.0 dB up to an input of 6.1 GHz and 33.0 dB up to 19.9 GHz; 100 GS/s possible. By the usual formula (dB - 1.76)/6.02 this is 5.7 and 5.2 effective bits (my arithmetic). 845 mW at 100 GS/s and 22 GHz of input bandwidth: search excerpt, not checked.
2. A. Zandieh, P. Schvan, S. P. Voinigescu, "Design of a 55-nm SiGe BiCMOS 5-bit Time-Interleaved Flash ADC for 64-Gbd 16-QAM Fiberoptics Applications", IEEE J. Solid-State Circuits 54 (2019), doi 10.1109/JSSC.2019.2917155. Read: abstract (OpenAlex). Used: two 5-bit flash converters clocked at 64 GHz in turn (128 GS/s), 4 effective bits for inputs up to 32 GHz (measured with the converter back to analogue on the same chip), 1.25 W.
3. S. Shahramian, S. P. Voinigescu, A. Chan Carusone, "A 35-GS/s, 4-Bit Flash ADC With Active Data and Clock Distribution Trees", IEEE J. Solid-State Circuits (2009), doi 10.1109/JSSC.2009.2020657. Read: abstract (OpenAlex). Used: full scale 0.24 V peak to peak, differential; 3.7 effective bits at 8 GHz, better than 3 bits up to 11 GHz without the track-and-hold stage; 4.5 W.
4. X.-Q. Du, "Parallel-Analog/Digital-Umsetzer fuer Gigabaud-Applikationen", doctoral thesis, University of Stuttgart (2021), doi 10.18419/opus-11566. Read: abstract (OpenAlex). Used: 4-bit flash converter, 3.8 effective bits at best at 35.84 GS/s, 3 bits up to 20 GHz of input.
5. T. Jian, "256-GS/s Analog-to-Digital Converter Frontend in 130-nm Complementary SiGe BiCMOS Technology", master's thesis, University of Toronto (2026). Read: abstract (OpenAlex). Used: the sampling front end alone (one signal split into two): 5, 4 and 3 effective bits at 225, 240 and 258 GS/s for inputs of 0.6 V peak to peak up to 111 GHz.
6. K. Sun, "A 56-GS/s 8-Bit Time-Interleaved SAR ADC in 28-nm CMOS", thesis, Southern Methodist University (2018). Read: abstract (OpenAlex). Used: 5.2 effective bits up to half the sampling rate, 31.5 GHz of input bandwidth.
7. S. Daneshgar, Z. Griffith, M. Seo, M. J. W. Rodwell, "Low Distortion 50 GSamples/s Track-Hold and Sample-Hold Amplifiers", IEEE J. Solid-State Circuits (2014), doi 10.1109/JSSC.2014.2329843. Read: abstract (OpenAlex). Used: 50 GS/s in InP; third-order intercept at the input above +16 dBm (track and hold) and +17 dBm (sample and hold) for inputs up to 22 GHz.
8. K. Tang, Q. Meng, Z. Wang, T. Guo, "A low power 20 GHz comparator in 90 nm CMOS technology", J. Semiconductors 35, 055002 (2014), doi 10.1088/1674-4926/35/5/055002. Read: abstract (OpenAlex). Used: 20 GHz clock, 14 mW, fit for 4 bits up to half the sampling rate and 5 bits with oversampling.
9. B. Murmann, "ADC Performance Survey 1997-2026", github.com/bmurmann/ADC-survey. Read: the front page only; its tables were not opened.

## Jitter (P3)

10. A. Khilo and 26 others (last author F. X. Kaertner), "Photonic ADC: overcoming the bottleneck of electronic jitter", Optics Express 20, 4454 (2012), doi 10.1364/OE.20.004454. Read: abstract (OpenAlex). Used: 41 GHz read with 7.0 effective bits, which needs 15 fs of jitter; said to be 4 to 5 times better than the best electronic converters of that time (so 60 to 75 fs there, my arithmetic).

## Taking a constant wave away before the receiver (P3)

11. C. E. Calosso, A. C. Cardenas Olaya, E. Rubiola, "Phase-Noise and Amplitude-Noise Measurement of DACs and DDSs", Joint Conference of the IEEE Int. Frequency Control Symposium and the European Frequency and Time Forum (2019), doi 10.1109/FCS.2019.8856100. Read: abstract (OpenAlex). Used: the carrier is made 30 to 40 dB smaller by adding a reference wave of nearly the same size and the opposite phase; what is left is amplified and then measured.
12. E. N. Ivanov, M. E. Tobar, R. A. Woode, "Microwave interferometry: application to precision measurements and noise reduction techniques", IEEE Trans. Ultrasonics, Ferroelectrics and Frequency Control 45, 1526 (1998), doi 10.1109/58.738292. Read: abstract (OpenAlex). Used: noise floor of about -193 dBc/Hz, 40 dB better than usual systems, limited by the thermal noise of the lossy parts.
13. M. Kucharski, W. A. Ahmad, H. J. Ng, D. Kissinger, "Monostatic and Bistatic G-Band BiCMOS Radar Transceivers With On-Chip Antennas and Tunable TX-to-RX Leakage Cancellation", IEEE J. Solid-State Circuits (2020), doi 10.1109/JSSC.2020.3041045. Read: abstract (OpenAlex). Used: a tunable canceller on the chip at 140 to 220 GHz takes the transmitter's own wave out of the receiver and lowers the noise close to it.
14. A. Stofberg, "IQ reflected power canceller for an FMCW radar", thesis, Stellenbosch University (2014). Read: abstract (OpenAlex). Used: more than 45 dB of cancellation in a loop that adjusts two modulators.
15. D. Bharadia, E. McMilin, S. Katti, "Full duplex radios", ACM SIGCOMM (2013), doi 10.1145/2486001.2486033. Read: abstract (OpenAlex). Used: the own transmitted wave is cancelled down to the receiver's noise, in an analogue and a digital step.

## Added 12:33 JST

### Receivers that tell four levels at one read (P3)

16. Y. Gu, J. Lambrecht, S. Niu, A. Vandierendonck, C. Bruynsteen, G. Coudyzer, K. De Bruyn, J. Bauwelinck, X. Yin, P. Ossieur, "A 160 Gb/s PAM-4 Optical Receiver Using a Fully Differential Transimpedance Amplifier in SiGe BiCMOS", J. Lightwave Technology 42, 8237 (2024), doi 10.1109/JLT.2024.3428320. Read: abstract (OpenAlex). Used: four levels at 80 gigasymbols per second; the stated sensitivity is for an error rate of 2.4e-4, which is then corrected by a code; 0.99 pJ per bit for the amplifier.
17. K.-C. Chen, W. W.-T. Kuo, A. Emami, "A 60-Gb/s PAM4 Wireline Receiver With 2-Tap Direct Decision Feedback Equalization Employing Track-and-Regenerate Slicers in 28-nm CMOS", IEEE J. Solid-State Circuits (2020), doi 10.1109/JSSC.2020.3025285. Read: abstract (OpenAlex). Used: four levels (three thresholds) at 30 gigasymbols per second with fewer than 1e-12 errors, 1.1 pJ per bit.
18. D. Wang and others, "A 56-Gbps PAM-4 Wireline Receiver ... in 65-nm CMOS", IEEE Trans. Circuits and Systems I (2021), doi 10.1109/TCSI.2021.3125355. Read: abstract (OpenAlex). Used: four levels at 28 gigasymbols per second, errors below 1e-10, 4.75 pJ per bit.
19. D. Patel, A. Sharif-Bakhtiar, A. Chan Carusone, "A 112-Gb/s -8.2-dBm Sensitivity 4-PAM Linear TIA in 16-nm CMOS With Co-Packaged Photodiodes", IEEE J. Solid-State Circuits (2022), doi 10.1109/JSSC.2022.3218558. Read: abstract (OpenAlex). Used: four levels at 56 gigasymbols per second with symbol errors of 4.8e-4, 47 mW.
20. G. Zhang, J. Zhou, Y. Liu, T. Cao, Y. Qiu, B. Li, "A low sampling clock, high bandwidth, master-slave track and hold amplifier", Int. J. RF and Microwave Computer-Aided Engineering (2019), doi 10.1002/mmce.22005. Read: abstract (OpenAlex). Used: track-and-hold stage with nearly 20 GHz of bandwidth: 0.5 mV rms of noise at its output, 1.3 W.
21. Y. Zhu and others, "A 38GS/s 7b Time-Interleaved Pipelined-SAR ADC", TechRxiv (2023), doi 10.36227/techrxiv.22179467. Read: abstract (OpenAlex). Used: 20 GHz of bandwidth, 64 fJ per conversion step.
22. M. M. Ayesh, S. A. Ibrahim, M. M. Aboudina, "A Low-Power 20-Gb/s Discrete-Time Analog Front-End for ADC-Based Serial Link Equalizers", arXiv 1902.00233 (2019). Read: abstract (OpenAlex). Used: 4-bit converter with 3.67 effective bits at 20 GS/s for an input of 600 mV (differential).

### Jitter of clocks near 100 GHz (P3)

23. Y. Liang and others, "An 88.2-to-102.5-GHz Phase-Locked Signal Source ... 67.6-fs rms Integrated Jitter in 28-nm CMOS", IEEE Trans. Microwave Theory and Techniques (2026), doi 10.1109/TMTT.2026.3682280. Read: abstract (OpenAlex). Used: 67.6 fs rms, integrated from 1 kHz to 100 MHz.
24. F. Hong, J. Chen, P. Guan, S. Kumar, R. B. Staszewski, T. Siriburanon, "A 24.5-45.2-GHz Low-Jitter Compact Differentially Injection-Locked Clock Multiplier With Folded-Inductor-Based Magnetic-Flux Cancellation", IEEE J. Solid-State Circuits 61, 1410 (2025), doi 10.1109/JSSC.2025.3640957. Read: abstract (OpenAlex). Used: 32.83 fs rms at 39.5 GHz.
25. S. Zhao, thesis, Hong Kong University of Science and Technology (2025), doi 10.14711/thesis-hdl151292. Read: abstract (OpenAlex). Used: 61.1 fs at 10 GHz.
26. I. S. Kudelin, W. D. Groman and others, last author S. A. Diddams, "Photonic chip-based low-noise microwave oscillator", Nature 627 (2024), doi 10.1038/s41586-024-07058-z. Read: abstract (OpenAlex). Used: 20-GHz wave with a phase noise of -135 dBc/Hz at 10 kHz from the carrier.
27. X. Xie and others, last author Y. Le Coq, "Photonic microwave signals with zeptosecond-level absolute timing noise", Nature Photonics (2016), doi 10.1038/NPHOTON.2016.215. Read: title and authors only (the data base holds no abstract). Used: only that such work exists.

### Taking the part that is common to all levels away, in circuits that add many cells on one line (P3)

28. T. P. Xiao, B. Feinberg, C. H. Bennett, V. Prabhakar, P. Saxena, V. Agrawal, S. Agarwal, M. J. Marinella, "On the accuracy of analog neural network inference accelerators", IEEE Circuits and Systems Magazine (2022), doi 10.1109/MCAS.2022.3214409, arXiv 2109.01262. Read: the text on ar5iv, through the web reader, characters 0 to 100000 (its sections 5 and 6). Used: a pair of cells whose outputs are subtracted doubles the range of the signal while the errors of the cells grow by the square root of 2 only; taking away a constant afterwards ("offset subtraction") leaves every cell with a large current and a large error, and the wanted output fills only 10 to 20 % of the converter's range.
29. X. Li, W. Yang, L. Huang, H. Chen, Q. Wang, Z. Mao, W. Sheng, "RACE: Range-Aware Centering and Encoding for Low-Resolution ADCs in RRAM-Based Computing-in-Memory", Electronics 15, 5801 (2026), doi 10.3390/electronics15245801. Read: abstract (OpenAlex). Used: the background current is cancelled before the converter, which halves the largest span of the signal; the whole scheme saves two to three bits of the converter.
30. H. Valavi, P. J. Ramadge, E. Nestler, N. Verma, "A 64-Tile 2.4-Mb In-Memory-Computing CNN Accelerator Employing Charge-Domain Compute", IEEE J. Solid-State Circuits (2019), doi 10.1109/JSSC.2019.2899730. Read: abstract (OpenAlex). Used: many cells are added through capacitors on one line, for a better ratio of signal to noise.

### Asked and not found

- A measured drift of the phase of a 1-THz wave on a chip with temperature or time: one search, nothing found.
- Input noise or sensitivity in mV of a clocked comparator at 50 GHz or more: two searches in OpenAlex, no abstract gives it.

## Added 12:39 JST

31. K. Thirunavukkuarasu, M. Langenbach, A. Roggenbuck, E. Vidal, H. Schmitz, J. Hemberger, M. Grueninger, "Self-normalizing phase measurement in multimode terahertz spectroscopy based on photomixing of three lasers", Applied Physics Letters (2015), doi 10.1063/1.4906374. Read: abstract (OpenAlex). Used: in a coherent terahertz receiver whose reference comes from the same source as the signal, a second tone runs through the same paths, shows the drift of the difference of the paths and takes it out; what is left is 1 to 2 micrometres. (1 to 2 micrometres are 1.2 to 2.4 degrees at 1 THz, my arithmetic.)
32. W. Steinhoegl, G. Schindler, G. Steinlesberger, M. Traving, M. Engelhardt, "Comprehensive study of the resistivity of copper wires with lateral dimensions of 100 nm and smaller", J. Applied Physics (2004), doi 10.1063/1.1834982. Read: abstract (OpenAlex). Used: wires 40 to 1000 nm wide; the resistivity of wires 50 nm wide is about twice that of wide ones.
33. D. Dass and others, "28 GBd PAM-8 transmission over a 100 nm range using an InP-Si3N4 based integrated dual tunable laser module", Optics Express (2021), doi 10.1364/OE.421929. Read: abstract (OpenAlex). Used: eight levels at 28 gigasymbols per second over fibre; the abstract as I saw it gives no error rate.
34. X. Pang and others, "Experimental Study of 1.55-um EML-Based Optical IM/DD PAM-4/8 Short Reach Systems", IEEE Photonics Technology Letters (2017), doi 10.1109/LPT.2017.2662948. Read: abstract (OpenAlex). Used: eight levels at 96 Gbit/s (32 gigasymbols per second, my arithmetic); no error rate seen.

## Added 12:50 JST

35. C. Wang, I. Abdo, C. Liu, C. da Gomez, J. C. Mayeda, H. Herdian, W. Wang, X. Fu, D. You, A. B. Shehata, S. Park, Y. Wang, J. Pang, H. Sakai, A. Shirane, K. Okada, "A Sub-THz Full-Duplex Phased-Array Transceiver With Self-Interference Cancellation and LO Feedthrough Suppression", IEEE J. Solid-State Circuits 59, 978 (2024), doi 10.1109/JSSC.2024.3353067. Read: abstract (OpenAlex). Used: at 88 to 136 GHz the own transmitted wave is made 35 dB smaller by differential feeding of the antennas; a canceller on the chip adds 20 dB; more than 60 dB in all over a bandwidth of 2 GHz.

Asked in addition and not found (three searches in OpenAlex between 12:48 and 12:50): a canceller for a constant wave near 1 THz; the drift of the phase of a 1-THz wave on a chip; the sensitivity in mV of a decision circuit near 100 Gbit/s (eight records, none gives it).

## Added 17:54 JST by the second subagent

"Abstract (OpenAlex)" as above. No PDF was opened.

### What a decision circuit or comparator needs at its input (P3)

36. He Wenwei, Meng Qiao, "A 40GS/s low-power BiCMOS comparator for ultra-high speed ADC", 9th Int. Symposium on Communication Systems, Networks and Digital Signal Processing (CSNDSP), Manchester (2014). Read: record with abstract (manuscript.isc.ac/Inventory/49/120648.htm). Used: 40 GS/s, input sensitivity below 10 mV with an input at half the sampling rate, about 28 mW at 3.3 V.
37. Z. Huang, L. Zhou, Y. Su, Z. Jin, "A 20-GHz ultra-high-speed InP DHBT comparator", J. Semiconductors 33, 075003 (2012), doi 10.1088/1674-4926/33/7/075003. Read: abstract and author list (OpenAlex). Used: input sensitivity 6 mV at a clock of 10 GHz and 16 mV at 20 GHz; 440 mW.
38. A. Konczykowska, F. Jorge, A. Kasbari, W. Idler, L. Giraudet, K. Schuh, B. Junginger, J. Godin, "High-sensitivity decision circuit in InP/InGaAs DHBT technology and 40-80 Gbit/s optical experiments", Electronics Letters 39, 1532 (2003), doi 10.1049/el:20030941. Read: record with abstract (manuscript.isc.ac/Inventory/49/819927.htm) and OpenAlex. Used: input sensitivity 30 mV at 43 Gbit/s.
39. A. Konczykowska, last author J. Godin, "High-sensitivity InP/InGaAs DHBT decision circuit - design and application in optical and system experiments at 40-43 Gbit/s", IEEE Trans. Microwave Theory and Techniques (2005), doi 10.1109/TMTT.2005.845712. Read: abstract (OpenAlex). Used: input sensitivity 15 mV at 40 Gbit/s.
40. K. Ishii, last author E. Sano, "High-input-sensitivity, low-power 43 Gbit/s decision circuit using InP/InGaAs DHBTs", Electronics Letters (2002), doi 10.1049/el:20020416. Read: abstract (OpenAlex). Used: 50 mV at 43 Gbit/s, phase margin 201 degrees, 0.7 W.

### More converters and samplers at 50 to 72 gigasamples per second (P3)

41. L. Kull, last author T. Toifl, "A 24-to-72GS/s 8b time-interleaved SAR ADC with 2.0-to-3.3pJ/conversion and >30dB SNDR at Nyquist in 14nm CMOS FinFET", IEEE International Solid-State Circuits Conference (2018), doi 10.1109/ISSCC.2018.8310332. Read: abstract (OpenAlex). Used: at 72 GS/s 39.3 dB of signal over noise and distortion for slow inputs and 30.4 dB at an input of 36 GHz, 235 mW; 97 mW at 48 GS/s. By the usual formula 6.2 and 4.8 effective bits (my arithmetic).
42. J. Deza, A. Ouslimani, A. Konczykowska, A.-E. Kasbari, J. Godin, G. Pailler, "70 GSa/s and 51 GHz bandwidth track-and-hold amplifier in InP DHBT process", Electronics Letters (2013), doi 10.1049/el.2013.0271. Read: abstract (OpenAlex). Used: 70 GS/s, 51 GHz of bandwidth, total harmonic distortion below -37 to -46 dB; it gives no noise.

Added 18:09 JST:

43. B. Vatankhahghadim, "Practical Considerations of Discrete Multitone Modulation for High-Speed Wireline Links", thesis (2023). Read: abstract (OpenAlex; it gives no doi). Used: 1.26 mV rms of noise at the receiver's input is assumed there together with converters at 80 GS/s. This is a value used in a simulation, not a measured one.

Checked again at the data base by the second subagent (17:50 to 18:09 JST): sources 2, 3, 11 and 13. Rate, effective bits, power and full scale (2, 3), the 30 to 40 dB of cancellation (11) and the tunable canceller (13) stand in the abstracts as quoted above.

Asked again and not found: a measured input noise in mV of a comparator or slicer at 50 GHz or more (one web search, two searches in OpenAlex).

Added 18:21 JST:

44. A. S. Yonar, P. A. Francese, M. Braendli, M. Kossel, T. Morf, J. E. Proesel and 21 others, "An 8-bit 56GS/s 64x Time-Interleaved ADC with Bootstrapped Sampler and Class-AB Buffer in 4nm CMOS", VLSI Technology and Circuits (2022). Read: the publisher's page of the paper with abstract and a part of the results (research.ibm.com/publications/an-8-bit-56gss-64x-time-interleaved-adc-with-bootstrapped-sampler-and-class-ab-buffer-in-4nm-cmos). Used: full scale 0.8 V peak to peak, differential; 6.5 effective bits at low frequency and more than 5.2 up to half the rate; more than 27 GHz of bandwidth; 240 mW.
45. M. Weizel, J. C. Scheytt, F. X. Kaertner, J. Witzens, "Optically clocked switched-emitter-follower THA in a photonic SiGe BiCMOS technology", Optics Express (2021), doi 10.1364/OE.425710. Read: abstract (OpenAlex), 18:22 JST. Used: track-and-hold stage clocked by light: more than 65 GHz of bandwidth, 5.5 effective bits up to 45 GHz, jitter 55.8 to 80 fs rms; the sampling rate is not in the abstract as I saw it.
46. L. Wu, M. Weizel, J. C. Scheytt, a track-and-hold amplifier for 40 GS/s in 130-nm SiGe BiCMOS (IEEE Int. Conf. on Electronics, Circuits and Systems). Read: search excerpt of the record ris.uni-paderborn.de/record/24052 only (the server closed the connection three times): **not checked**. Used: 40 GS/s, 7.5 effective bits at 1 GHz and more than 5 up to 15 GHz, 70 GHz of bandwidth, 440 mW.

### The electrons' cooling time with a conducting layer close by (P1, P4). Added 18:31 JST

47. Y. Huang, A. Nivedan, F. Ludwig, B. Liu, M. Debaets, S. Brems, H. I. Wang, A. Principi, D. Van Thourhout, C. Haffner, A. W. Cummings, K.-J. Tielrooij, "Graphene-based Photodetector with Engineered Hot Carrier Cooling Dynamics", arXiv:2605.23646 (22 May 2026). Read: abstract page and the full text in HTML, through the web reader. Used: graphene between layers of WSe2 (chosen because it suppresses the cooling by hyperbolic phonons that hBN gives), measured before and after a layer of graphite was put about 6.1 nm away: cooling time about 1.2 ps without and 2.2 ps with the graphite at the same absorbed power, up to a factor of four at low power; small heating. The explanation given there: the graphite screens the electrons from each other, they collide less often, and cooling through optical phonons gets slower. For a distance of 1.3 nm they expect about twelve times the time without graphite (a projection, not measured). It is the nearest published case to an arm between metal gates 5 nm away that was found in three rounds. It was not measured with hBN, and not with metal on both sides.
48. M. Kim, S. G. Xu, A. I. Berdyugin, A. Principi, S. Slizovskiy, N. Xin, P. Kumaravadivel, W. Kuang, M. Hamer, R. Krishna Kumar, R. V. Gorbachev, K. Watanabe, T. Taniguchi, I. V. Grigorieva, V. I. Fal'ko, M. Polini, A. K. Geim, "Control of electron-electron interaction in graphene by proximity screening", Nature Communications 11, 2339 (2020), arXiv:1911.10128. Read: abstract (arXiv page), 18:35 JST; the full text at PMC stands behind a check for robots, which I left alone. Used: a metal gate close by makes the electrons collide less often, and this becomes important only at a distance of a few nanometres. The abstract gives no number for 5 nm.

Checked again at 18:39 JST: source 28 (arXiv page: authors, journal, year right; the abstract says that the errors matter less when the analogue quantities are proportional to the weights; the statements on pairs of cells and on offset subtraction are in the full text that the first subagent read) and source 29 (abstract: the background current is cancelled before the converter, two or three bits fewer, as quoted).

Checked again at 19:06 JST: round 2's source 20 (mixer at 850 GHz): 9.25 dB and 2660 K (double sideband) at room temperature stand in the abstract.
