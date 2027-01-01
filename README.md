# NVIDIA eGPU AI Rig Guides

## Table of contents

* [Start here](START_HERE.md)
* [RTX 3070 Ti decision table](rtx3070ti/README.md)
* [Qwen3 8B baseline](rtx3070ti/Qwen3_8B.md)
* [Qwen4 35B A3B](rtx3070ti/Qwen4_35B_A3B.md)
* [Muse Glimmer 1.5](rtx3070ti/Muse_Glimmer_1_5.md)
* [DeepSeek V4.1 Flash 1214](rtx3070ti/DeepSeek_V4_1_Flash_1214.md)
* [Verification](VERIFY.md)
* [Rollback](ROLLBACK.md)
* [Documentation maintenance](Docs_Maintenance.md)
* [HTML topic and tag index](Index.html)
* [Mind map](Mind_Map.html)

Standalone model selection and verification guides for one RTX 3070 Ti with 8 GiB VRAM. Start with the [HTML table of contents](Index.html), [mind map](Mind_Map.html) or [Start here](START_HERE.md).

This documentation release does not contain model weights, drivers, installations, private addresses, boot profiles or original repository history. It does not replace the full engineering project. Native RTX 3070 Ti inference was not run during drafting.

To refresh documentation, run `python Build_Docs.py --write`, then `python Build_Docs.py --check`. See [Verify](VERIFY.md) before making a release.

Writing standard: [AI Prose](https://github.com/PurpleIndustriesAI/AI_Prose). Preserve exact model names, commands, official terms, uncertainty and source attribution.
