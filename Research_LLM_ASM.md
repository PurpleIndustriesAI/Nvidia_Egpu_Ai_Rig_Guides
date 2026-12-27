# llm.asm benchmark research and hardware compatibility

**Research only. Unsupported runtime:** The linked project includes privileged bare metal execution, model-generated operating system changes and network control surfaces. This guide does not include or authorize those features, a boot image, an installer, driver changes, source execution or automatic updates. The original eGPU inference workflow remains unchanged.

Review date: 2026-12-27. Model attribution: Astra / OpenAI assistant, exact model identifier not supplied. Tags: benchmark, inference, Qwen4, hardware, eGPU, provenance, license, limitations.

## Published measurements versus social claims

A social media claim attributes more than 300 decode tokens per second to the RTX 3090 running Qwen4 35B, compared with 115 for llama.cpp. The pinned upstream [llm.asm README](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/README.md) reports different figures for its specific Qwen4 configuration. The repository had no published release assets at the review date. All results below are publisher reports rather than independently reproduced measurements.

| Hardware / mode | Model and quantization | Context / workload | Prefill, tok/s | Decode, tok/s |
|---|---|---|---:|---:|
| RTX 3090 24GB, bare metal | Qwen4-35B-A3B UD-IQ4_XS with separate PLE and MTP | 64K FP16 KV configuration; short context decode, MTP K1 | 3093 (pp512) | 145–150; peak153.5 |
| RTX 3090 24GB, bare metal | same model | 12.2K observed context | unknown | 134.8 |
| RTX 3090 24GB, bare metal | Qwen3.5-35B-A3B Q4_K_M | 64K FP16 KV configuration | unknown | 194–226 |
| RTX 3090 24GB, Linux static | Qwen3.5-35B-A3B Q4_K_M | pp512/tg64; different model | 5609.5 | 224.55 |
| RTX 5090 Laptop 24GB, Linux static | Qwen4-35B-A3B UD-IQ4_XS | reported greedy generation with MTP | separate run | 175–182 |
| RX 7900 XTX Linux | Qwen4-35B-A3B UD-IQ4_XS | greedy, 128 generated tokens, cached files, median of 3 | about 260 at long prompts | 115 short, 109 longer |

A value of 115 tok/s also appears in the separate AMD result for this engine, not evidence of an RTX 3090 llama.cpp baseline. The quoted social comparison is therefore unverified. Context configuration is not always the observed prompt length. Prefill rate, decode rate, first-token latency and total duration are separate metrics. Multi-token prediction can change measured decode throughput; keep it distinct from non-speculative, single-token decoding.

Upstream reports 22,398 MiB of device memory occupied out of 24,576 MiB for its flagship 64K Qwen4 configuration, plus roughly 30.4 GiB usable system memory for models and supporting data. The separate PLE table uses host RAM. This is a measured publisher configuration, not a universal model size or fit guarantee. The 8 GiB RTX 3070 Ti hybrid example in [Qwen4 35B A3B](rtx3070ti/Qwen4_35B_A3B.md) is a different quantization, engine and context, not equivalent.

## Hardware and operating system compatibility

These are generic desktop SKU specifications from NVIDIA, not observations of devices or available VRAM. Laptop variants, external enclosures, host memory reservation, link and power can differ.

| Family | Typical official desktop dedicated VRAM | Pinned upstream status |
|---|---|---|
| RTX 3060, Ampere SM86 | 8 or 12 GB | Family target; published verified RTX 3090 benchmark does not establish this SKU. |
| RTX 3070 Ti, Ampere SM86 | 8 GB | Family target; exact flagship full-GPU footprint exceeds capacity. Use existing ordinary hybrid guide. |
| RTX 3080, Ampere SM86 | 10 or 12 GB | Family target; no external GPU topology measurement. |
| RTX 3090, Ampere SM86 | 24 GB | Publisher test hardware for the flagship Qwen4 configuration. No local reproduction. |
| RTX 4070, Ada SM89 | 12 GB | Upstream Ada verified on RTX 4090 bare metal and separate Linux L4/L40S; no exact RTX 4070 acceptance. |
| RTX 5070 Ti, Blackwell SM120 | 16 GB | Architecture classification; exact upstream test not established. |
| RTX 5080, Blackwell SM120 | 16 GB | Named target, bare metal untested per upstream. RTX 5090/5090 Laptop results are separate. |
| RX 7900 XTX, AMD RDNA3 | Refer to exact board specification | Publisher Linux results only. Not evidence for all AMD architectures. |
| Radeon AI PRO R9700, AMD RDNA4 | Refer to exact board specification | Linux dense Qwen3 experiment; 35B MoE and multi-GPU support not established there. |
| Apple Silicon / macOS | Refer to exact model | Native Metal/Apple Silicon support not established for this x86-64 engine. |

The published full-GPU footprint does not fit into nominal 8–16 GB configurations. Smaller context, quantization or offload could have different requirements but are unmeasured here. No automatic VRAM pooling, eGPU bandwidth equivalence or performance projection is implied.

The upstream Linux static variant dispenses with certain user libraries but still requires supported NVIDIA kernel drivers or an AMD KFD stack. It does not prove a standard Windows runtime or macOS package. Its UEFI mode is a separate privileged research architecture and is outside this guide's installation scope. Exact board support, safe ordinary driver compatibility, and package trust remain unresolved. Do not modify boot, firmware, drivers or disks to reproduce these figures.

## License and scope

[Exact upstream license](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/LICENSE) is MITNC-1.0 (LicenseRef-MITNC-1.0), a custom restricted grant, not ordinary MIT. Section 2 excludes specified Anthropic parties and systems, restricts knowingly providing covered material to excluded parties, and reserves rights; redistribution and derivatives must preserve notices and applicable restrictions. No Claude/Claude Code source handoff, cloning or implementation reuse is part of this guide. Compliant independent use still requires license and third-party term review. This independent note summarizes public metadata; it contains no upstream code or model weights.

## Review method and acceptance criteria

For a separately approved comparison using a conventional local inference engine, record exact model/quant/weights hash, tokenizer, runtime revision, GPU SKU, driver, OS, available VRAM, host RAM, KV precision, context, batch/concurrency and cache state. Capture output token count per wall second, input prefill, first-token latency, total time, p50/p95 over separately declared cold and warm trials, memory peak, quality checks, errors and energy if measured. Use identical prompts and model settings for a fair baseline. Record MTP separately. Never extrapolate benchmark results to different hardware.

Fictional arithmetic only: 512 input tokens in 2 s is 256 tok/s prefill; 64 output tokens in 4 s is 16 tok/s decode. These numbers are not run results. Missing or nonpositive time, unknown hardware/model identity, context/quant mismatch, unsupported package or incomplete evidence returns unknown or unsupported, not a measured win.

Qwen 4 35B implementation guidance: maintain a read-only structured comparison with the values and provenance above; decline to compare incompatible rows; unit test fictional arithmetic, zero denominator and mismatched hardware/context/quantization. Dots and Astra may independently review benchmark metadata. Command Core and Hermes integration is limited to a future ordinary read-only status display with separately verified compatibility; not an installed integration, no model-triggered operations, privileged execution, endpoint or new access. Clearly label the upstream license restriction and unsupported runtime. Do not run or clone the referenced engine for this task.

Wiki navigation: [Start here](START_HERE.md), [HTML index](Index.html), [mind map](Mind_Map.html). Research branch: source provenance → model and hardware → measurement type → comparable conditions → limitations and review. These are documentation only, not a release or installation.

## Additional social source

[Instagram reel by @asharasjad](https://www.instagram.com/asharasjad/reel/Dhb4F8PxG2N/) was reviewed directly in the public browser on December 26, 2026 at approximately 7:55 PM Pacific. Instagram displayed December 26 and a relative age of 54 minutes, suggesting publication around 7 PM Pacific; exact timestamp unavailable. The caption describes the RTX 3090 booting directly into Qwen4 35B with llm.asm rather than Windows or Linux. It does not provide an independently reproducible benchmark or a new verified hardware acceptance. A comment reported RTX 5090 operation, which is anecdotal and distinct from the documented upstream measurements. No runtime installation or boot changes were performed.

## Primary sources

- [Pinned upstream overview](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/README.md)
- [Pinned engine overview](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/00-engine/README.md)
- [Ada support notes](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/00-engine/PORTING_SM89.md)
- [Blackwell support notes](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/00-engine/PORTING_SM120.md)
- [AMD gfx1100 measurements](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/00-engine/kernels/gfx1100/README.md)
- [AMD gfx1201 documentation](https://github.com/alesha-pro/llm.asm/blob/5ee4205c1a4db3755daa1fddc59aa2cd214c16a8/00-engine/kernels/gfx1201/README.md)
- [NVIDIA compute capability](https://developer.nvidia.com/cuda/gpus)
- [NVIDIA 30 Series](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/)
- [NVIDIA RTX 4070 family](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4070-family/)
- [NVIDIA RTX 5070 family](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5070-family/)
- [NVIDIA graphics card comparison](https://www.nvidia.com/en-us/geforce/graphics-cards/compare/)
