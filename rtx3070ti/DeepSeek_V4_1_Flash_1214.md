# DeepSeek V4.1 Flash 1214: No go on this GPU

Do not download the full model or launch it on a single RTX 3070 Ti for this profile. The [Unsloth deployment guide](https://unsloth.ai/docs/models/deepseek-v4.1-flash) and [UD-IQ1_S file set](https://huggingface.co/unsloth/DeepSeek-V4.1-Flash-1214-GGUF/tree/main/UD-IQ1_S) describe approximately 233 GB across five shards even at this very low precision. The smaller number for a special offload configuration is not an 8 GiB VRAM fit result. Host memory, SSD I/O and the correct specialized engine all matter. A normal desktop or laptop with this GPU is not the recommended target; the laptop's power envelope and an eGPU link can only add pressure.

Do not run a model download or a server as a hardware check. Verify hardware and current disk headroom read only instead:

## Table of contents

* [Windows](#windows)
* [Linux](#linux)
* [Shared setup](README.md)

## Windows
```powershell
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv
Get-PSDrive -PSProvider FileSystem | Select-Object Name,Free
```

## Linux
```sh
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv
df -h .
```

For this PC use [Qwen3 8B](Qwen3_8B.md), or call a separately approved host with its own tested limits. If another suitable machine is available, follow the exact pinned publisher runbook there, budget at least 300 GB of healthy NVMe space for the 233 GB pack and verify every shard. Do not treat the published minimum RAM for an optimized mode as a guarantee, and do not use swap to disguise a failed fit. No 3070 Ti launch command is provided because the recommended outcome is not to launch it. No process or GPU state needs to be rolled back. No native benchmark was run.
