# Sources of lane arch, second sitting

Read on 27 December 2026 from 17:07 to 17:24 JST, through the web search and a web reader that answers questions on a page ("reader").
"Search excerpt" = only what the search returned; such a number is **not checked** at the paper. Only engineering terms and reference
data went into the queries. Numbers "physics n" are the sources of `physics\sources.md`, taken over with what that file says about how they
were read. The scaling to one ternary product and to one token is not in any source; it is arithmetic of this lane (REPORT.md, Section 3).

## A. Energies per operation

1. H. Wang and others, "BitNet: Scaling 1-bit Transformers for Large Language Models", arXiv:2310.11453 (2023), Table 2. Read: the table, through the
   reader (ar5iv). At 7 nm: addition INT8 0.007 pJ, FP16 0.16, FP32 0.38; multiplication INT8 0.07, FP16 0.34, FP32 1.31. At 45 nm: 0.03, 0.4, 0.9 and 0.2,
   1.1, 3.7. It cites M. Horowitz, IEEE ISSCC 2014, and Y. Zhang and others, CVPR 2022. Estimates of single operations, not a measured chip.
2. "Where Do My Picojoules Go? Characterizing and Modeling Energy-Optimal SM Settings for Transformer Workloads", arXiv:2612.10019 (2026). Read: text
   through the reader. It quotes N. P. Jouppi and others, "Ten Lessons From Three Generations Shaped Google's TPUv4i", ISCA 2021: at 7 nm FP16 addition
   0.16 pJ, multiplication 0.34 pJ; 250 to 450 pJ for a 64-bit access to HBM2, that is 3.9 to 7.0 pJ per bit (my division). The ISCA paper was not read.

## B. Ternary chips

3. "TOM: A Ternary Read-only Memory Accelerator for LLM-powered Edge Intelligence", arXiv:2602.20662 (2026). Read: text through the reader. BitNet b1.58 2B,
   ternary weights in read-only memory on the chip, activations FP8, 7 nm, 56.9 mm2, 3,306 tokens/s at 5.33 W. Synthesis and simulation, not silicon.
   1.61 mJ per token is my division.
4. "BitROM: Weight Reload-Free CiROM Architecture Towards Billion-Parameter 1.58-bit LLM Inference", arXiv:2509.08542 (2025). Read: text through the
   reader. 65 nm, ternary weights; 20.8 TOPS/W with 4-bit activations, "5.2" beside it, which I take for 8-bit activations (two cycles). Post-layout
   simulation. The meaning of an operation is not given.
5. Z.-W. Lin, T.-S. Chang, "VitaLLM", arXiv:2604.27396 and arXiv:2605.00320 (2026). Read: text through the reader. BitNet b1.58 3B, 16 nm, 65.97 mW at 70.7
   tokens/s (first paper, post-layout), 59.12 mW at 72.46 tokens/s (second paper, "silicon prototype"). The weights come from an external memory; whether its
   energy is in the number is not stated. The 3.3 x 10^9 weights of that model are from memory, not from the page.
6. S. Kim, J. Lee, H.-J. Yoo, "Slim-Llama: A 4.69 mW Large-Language-Model Processor with Binary/Ternary Weights for Billion-Parameter Llama Model", IEEE ISSCC
   2025, pp. 421 to 423. Read: search excerpts, and as quoted in other papers: 28 nm, 25 to 200 MHz, 82.07 mW at 200 MHz, 60.0 TOPS/W (arXiv:2608.03229, its
   Table 5), 255.9 TOPS/W at 4-bit activations (no. 4). Not checked at the paper.

## C. Chips that hold a language model beside the arithmetic

7. NorthPole. (a) R. Appuswamy and others, IEEE HPEC 2024, through the page of D. Modha (September 2024): 3 billion parameters, INT4 weights and cache, 16 cards,
   28,356 tokens/s in all, less than 1 ms per token and user, 12 nm. (b) "A Scalable NorthPole System with End-to-End Vertical Integration ...",
   arXiv:2511.15950 (2025), text through the reader: 672 W of card power for (a); 224 MB of memory per chip; 8 billion parameters with 4-bit weights and 8-bit
   cache on 84 cards: 10.0 kW for six servers and 10,341 tokens/s, measured, 28 users.
8. Taalas HC1 (2026). Maker's page (taalas.com, "The path to ubiquitous AI"): Llama 3.1 8B, weights of 3 and 6 bits fixed in the chip, 17,000 tokens/s for one user,
   measured by the maker; no power given. CNX Software, 22 February 2026: 815 mm2 in 6 nm, 53 billion transistors, servers of 2.5 kW, own tries on the maker's
   demonstration 15,000 to 16,000 tokens/s. The Kaitchup (substack, 2026): about 250 W per card, ten cards in 2.5 kW. Read: the pages through the reader.
9. Y. Liu and others, "Hardwired-Neurons Language Processing Units as General-Purpose Cognitive Substrates", arXiv:2508.16151v2 (2025, 2026). Read: two thirds of the text
   through the reader. gpt-oss 120B with 4-bit weights in the wiring, 5 nm, 16 chips of 827 mm2, 249,960 tokens/s in all, 36 tokens per joule. Post-layout, not silicon.
   That the model uses 5.1 x 10^9 weights per token: search excerpt of the maker's release page (one other page says 5.7).
10. Cerebras WSE-3 (2024 by the dates of the pages). Read: search excerpts (IEEE Spectrum, The Register, the maker's press release). 44 GB of memory on 46,225 mm2, 21 PB/s.
17. P. Dong and others, "A 14.08-to-135.69 Token/s ReRAM-on-Logic Stacked Outlier-Free Large-Language-Model Accelerator ...", paper 31.1 of IEEE ISSCC 2026,
    arXiv:2605.09375. Read: abstract (55 nm, resistive memory stacked on logic) and search excerpt (LLaMA2-7B: 17.82 tokens/s, 123.41 mJ per token with a memory
    interface added by its authors).

## D. Macros and chips for products alone

11. H. Mori and others, digital compute-in-memory compiler in 3 nm, IEEE JSSC 61, 1502 (2026), doi 10.1109/JSSC.2025.3646072. Read: title and first lines of the abstract
    (page of the IEEE Solid-State Circuits Society): INT8 125 TOPS/W, FP16 29 TFLOPS/W. Voltage and conditions not seen.
12. H. Mori and others, "A 4nm 6163-TOPS/W/b 4790-TOPS/mm2/b SRAM Based Digital-Computing-in-Memory Macro Supporting Bit-Width Flexibility and Simultaneous MAC and Weight
    Update", IEEE ISSCC 2023. Read: search excerpt (the record page itself came back empty).
13. M. Le Gallo and others, "A 64-core mixed-signal in-memory compute chip based on phase-change memory for deep neural network inference", Nature Electronics (2023),
    arXiv:2212.02872. Read: text through the reader (ar5iv). 14 nm, 4,194,304 weights, 9.76 TOPS/W with 8-bit inputs and outputs in the quick read mode, one
    multiply-accumulate counted as two operations, 3 to 4 bits of effective precision; the digital units are not in the number.
14. H. Fujiwara and others, "A 5-nm 254-TOPS/W 221-TOPS/mm2 Fully-Digital Computing-in-Memory Macro ...", IEEE ISSCC 2022. Read: search excerpts; 4-bit weights and inputs
    and 0.5 V from the comparison table of arXiv:2605.16161 (text through the reader).
15. Resistive-memory macro of 8 Mb in 22 nm, 8-bit inputs and weights, 21.6 TOPS/W, IEEE JSSC 58, no. 1 (2023). Read: search excerpt; authors not seen.
16. "3D-NAND-CIM: A Hybrid-Bonded 3D-NAND-Flash-based Analog In-Memory-Compute macro offering 4.8M weights/mm2", arXiv:2611.27479 (2026). Read: text through the reader. 14 nm
    logic, 8-bit inputs, weights with 3 to 4 bits of effective precision, up to 4.2 TOPS/W, measured.
- "physics 22": 70.85 TOPS/W at 8 x 8 bits (ISSCC 2023, 12 nm), quoted in the text that lane physics read (arXiv:2407.12829).

## E. Looked at and not used

- d-Matrix Corsair: 30,000 tokens/s for a 70-billion model in one rack is the maker's projection; no power is published (search excerpts).
- Exstill, arXiv:2611.18859 (2026): projection for a 5-nm design that keeps weights and caches on the chip; 0.89 mJ per token as the floor of a 1.7-billion model (abstract).
- TerEffic, TeLLMe, TENET: ternary networks on programmable chips, 64 to 704 mJ per token (as quoted in no. 5).

## F. External and in-house sources

- Part III as text (`part6\sources\parts\Fable-Computer-Part-III.txt`): Sections 3.1, 3.3, 4.1, 4.5, 4.6, 5.1, 5.2, 8.1; Tables T4 to T6.
- The whitepaper of Ternary Bonsai 2.5 27B: rates on pp. 5 and 7, taken over from the first sitting, which lane check confirmed.
- Part VII (`part7\manuscript\part7.md`): Table 3, Sections 3.5, 4.3, 9.5, 11; `physics\sources.md` for all devices of the reader, the source, the tiers and the holders.

## To be known

- First authors that no page showed me are from memory: nos. 1, 7 (a) and 12; so is the full title of no. 12. The numbers are from the pages or excerpts as said.
- At about 17:08 JST the address of a course page that holds the ISCA 2021 paper answered with a PDF. The web tool stored it by itself in the session's tool folder. I did not
  open the file. After that I asked for no PDF address again.
- One page (community.cadence.com) refused the reader; two (ieeexplore.ieee.org, an HTML address of arXiv) came back empty. I left them alone.
- No page contained text that I took for an instruction.
