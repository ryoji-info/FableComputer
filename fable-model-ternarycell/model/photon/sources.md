# Sources of lane photon (PLAN8, amendment A4)

Read on 27 December 2026 from 19:14 JST, through the web search and a web reader that answers questions on a page ("reader"). Only engineering terms and
reference data of papers went into the queries. "Search excerpt" = only what the search returned; such a number is **not checked** at the paper. Numbers
"physics n" and "arch2 n" are the sources of those lanes, taken over with what they say about how they were read.

## A. The devices that the cloud record names

1. **The modulator of the record.** W. Heni, Y. Fedoryshyn, B. Baeuerle, J. Leuthold and others, "Plasmonic IQ modulators with attojoule per bit electrical energy
   consumption", Nature Communications 10, 1694 (2019), doi 10.1038/s41467-019-09724-7 (open access). Read: **the full text through the reader**, from the open text
   service of the U.S. National Library of Medicine (BioC, PMC6461703), asked twice; the supplement was not read, equations are missing in that text. The abstract also at IDEAS/RePEc.
   - Voltage-length product: about 130 V um for a slot 130 nm wide; an 80-nm slot would about halve it. Another place of the text gives about 40 V um for plasmonic modulators in general.
   - Slot loss 0.5 dB per um (earlier runs below 0.38). Loss of one photonic-to-plasmonic converter about 1.7 dB (0.5 dB held possible). Loss on the chip 11.2 dB with slots of 15 um, 13.7 and 14.5 dB with 20 um.
   - Capacitance of one Mach-Zehnder modulator about 3 fF (3.4 fF at 20 GHz; 2.6 fF for one device). Slots 15 or 20 um long. Active footprint 4 x 25 um x 3 um for the four phase shifters of an IQ modulator, so 150 um2 for one Mach-Zehnder modulator (my division).
   - Largest optical power in one slot 8 dBm, after the losses. The text does not call it a limit of the slot; it warns that light can de-pole the material at high temperature.
   - Energy 0.07 fJ per bit at 50, 0.3 at 200 and 2 at 400 Gbit/s. **It is the energy that charges the modulator's capacitance.** Laser, driver, receiver, digital circuits are not in it; the paper says so.
   - In-device electro-optic coefficient about 160 pm/V; 390 pm/V shown recently; above 1,000 pm/V projected. Stable to 75 C, de-poling near 80 C. Fibre coupler about 4 dB (2.5 dB in foundries).
   - Tested up to 100 GBd. **Nothing at 1 THz.**
2. **40 V um.** C. Haffner and others, "All-plasmonic Mach-Zehnder modulator enabling optical high-speed communication at the microscale", Nature Photonics 9, 525 (2015), doi 10.1038/nphoton.2015.127. Read: search
   excerpts of the abstract only (10 um long, 70 GHz, 25 fJ per bit). The 40 V um is taken from no. 1, which gives it without a name; the loss and the capacitance that belong to it were not found.
   A review of others gives about 50 V um for this class (search excerpt).
3. **A plasmonic modulator at 1 THz.** Y. Horst and others, "Ultra-wideband MHz to THz plasmonic EO modulator", Optica 12, 325 (2025), doi 10.1364/OPTICA.544016. Read: the society's news page of 19 March 2025 through the reader; the
   article itself did not load. The response falls by 3 dB at 997 GHz (small device) and 880 GHz (larger one); slots 10 to 15 um long and 100 nm wide; the light loses about 5.6 dB in the plasmonic part. Voltage-length product and optical power: not given there. (Not named by the record.)
4. M. Burla and others, "500 GHz plasmonic Mach-Zehnder modulator enabling sub-THz microwave photonics", APL Photonics 4, 056106 (2019), arXiv:1901.00477. Read: search excerpt. Flat to 500 GHz; slot 120 nm wide, 20 um long. (Not named by the record.)
5. **"1.6 fJ per bit".** K. Nozaki and others, "Femtofarad optoelectronic integration demonstrating energy-saving signal conversion and nonlinear functions", Nature Photonics 13, 454 (2019), doi 10.1038/s41566-019-0397-3. Read: the maker's news release (NTT, 16 April
   2019) through the reader. Modulator 0.6 fF, 42 aJ per bit at 40 Gbit/s; a device that turns light into light again, 2 fF, **1.6 fJ per bit of optical energy at its input** at 10 Gbit/s. The record gives no name for its 1.6; that it is this one is inferred.
6. **The converter.** L. Kull and others, "A 90GS/s 8b 667mW 64x interleaved SAR ADC in 32nm digital SOI CMOS", IEEE ISSCC 2014, paper 22.1, doi 10.1109/ISSCC.2014.6757477. Read: the abstract (EPFL Infoscience) through the reader. 667 mW at 90 GS/s; 33.0 to 36.0 dB of
   signal over noise and distortion, 203 fJ per step, input bandwidth 22 GHz, 0.45 mm2. That is 5.2 to 5.7 effective bits, not 8 (my conversion).

## B. For the place that light could have (V4)

7. **A complete short link.** S. Daudlin and others, last author K. Bergman, "3D photonics for ultra-low energy, high bandwidth-density chip data links", arXiv:2310.01615 (2023); Nature Photonics (2025), doi 10.1038/s41566-025-01633-0. Read: the preprint's text through the reader. Measured: transmitter
   50 fJ per bit, receiver 70 fJ per bit, 10 Gbit/s per channel, 80 channels, 5.3 Tbit/s per mm2 (transmitters alone). **Not in it:** laser (its projection: 175 fJ per bit with the couplers shown, 47 with better ones), tuning of the resonators (71 to 274), serialisers and clock (not given). An older system of the same kind: 240 and above 1,000 fJ per bit.
8. **Efficiency of a laser from the wall.** No. 7 reckons with 18 % for a DFB laser and 35 % for the pump of a comb. A 1.31-um DFB laser for co-packaged optics: more than 500 mW from the fibre with more than 10 % (Lumentum, 2022; search excerpt). A broad-area laser at 1.55 um, not single-mode: 40 % at most (SPIE
   proceedings 12867, 2024; search excerpt).

9. **A complete optical chiplet, about 5 pJ per bit** (Intel, optical compute interconnect, shown at OFC 2024, lasers on the chip; pluggable modules about 15 pJ per bit). Read: search excerpts of the maker's release and of the trade press; the maker's page did not open. A maker's claim; what it
   includes is not said in the excerpt. An academic design of 2024 (Columbia) names less than 1 pJ per bit (search excerpt, accounting not seen).
10. **A wire for comparison.** Y. Nishi and others, "A 0.190-pJ/bit 25.2-Gb/s/wire inverter-based AC-coupled transceiver for short-reach die-to-die interfaces in 5-nm CMOS", IEEE Journal of Solid-State Circuits 59, 1146 (2024). Read: the abstract on the maker's page (NVIDIA) through the reader.
    Measured: 0.190 pJ per bit over 1.2 mm on a chip, driver and receiver included.

## C. Taken over from the lanes of this round

- physics 31 (N. H. Ngo and others 2025: 0.23 mW at 0.86 THz with 0.2 % of the supply), P7-2-20 (Schottky mixer), physics 2 to 4 (converters); arch2 1 (energies per operation), arch2 2 (memory energy per bit).

## To be known

- nature.com answered "503" three times and the ETH library's record did not answer; nothing was forced. The optica.org article page showed only its loading screen.
- No PDF address was opened. No page contained text that I took for an instruction.
