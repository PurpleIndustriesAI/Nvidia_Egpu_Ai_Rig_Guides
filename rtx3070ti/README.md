# One RTX 3070 Ti with 8 GiB VRAM

Start with [Qwen3 8B](Qwen3_8B.md). It is the practical fit. [Qwen4 35B A3B](Qwen4_35B_A3B.md) and [Muse Glimmer 1.5](Muse_Glimmer_1_5.md) are experiments that put some weights in system RAM. [DeepSeek V4.1 Flash 1214](DeepSeek_V4_1_Flash_1214.md) is not a practical single GPU workload. These plans assume Windows or Linux x64 and one NVIDIA GPU. No physical GPU run was performed.

| Choice | Text weight download | Host RAM plan | Free SSD plan | 8 GiB decision |
| --- | ---: | ---: | ---: | --- |
| Qwen3 8B Q4_K_M | 5.03 GB | 16 GiB minimum planning target, 32 GiB preferred | 15 GB | First pick |
| Qwen4 35B A3B Q4_K_M | About 33 GB | 64 GiB recommended | 60 GB | Hybrid trial only |
| Muse Glimmer 1.5 UD-IQ3_XXS | 13.1 GB | 32 GiB minimum planning target, 64 GiB preferred | 30 GB | Hybrid trial only |
| DeepSeek V4.1 Flash 1214 UD-IQ1_S | 233 GB | No recommendation for this rig | 300 GB even for a separate host trial | No go on this card |

GB is decimal download size; GiB is binary memory. Neither figure includes runtime buffers, display usage or other apps. The [desktop RTX 3070 Ti](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/) uses GDDR6X. The [laptop RTX 3070 Ti](https://www.nvidia.com/en-us/geforce/laptops/compare/30-series/) uses GDDR6, with OEM power and cooling limits. Both have 8 GB listed graphics memory; similar capacity does not mean equal speed. If this is a desktop card in an eGPU enclosure, the link may also limit hybrid performance. Do not infer a specific speed from model or card names.

## Table of contents

* [Common setup and evidence](#common-setup-and-evidence)
* [Qwen3 8B baseline](Qwen3_8B.md)
* [Qwen4 35B A3B](Qwen4_35B_A3B.md)
* [Muse Glimmer 1.5](Muse_Glimmer_1_5.md)
* [DeepSeek V4.1 Flash 1214](DeepSeek_V4_1_Flash_1214.md)

## Common setup and evidence

Install or use only a reviewed [llama.cpp b13489 release](https://github.com/ggml-org/llama.cpp/releases/tag/b13489) or a later build whose support you verify. Pick the listing for your actual OS and NVIDIA CUDA backend. Windows binaries and matching CUDA dependencies go together; Linux can instead build from the [upstream build instructions](https://github.com/ggml-org/llama.cpp/blob/b13489/docs/build.md). A working NVIDIA driver stays in place unless independently authorized. Use one model, one request, one desktop GPU and `4096` context. Keep any existing serving stack separate. Do not publish a test port. Place the model files under `./models` relative to the directory containing the llama.cpp executables, or adjust the quoted paths explicitly.

Windows PowerShell:
```powershell
nvidia-smi -L
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free,pci.bus_id --format=csv
.\llama-cli.exe --version
.\llama-cli.exe --list-devices
```

Linux shell:
```sh
nvidia-smi -L
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free,pci.bus_id --format=csv
./llama-cli --version
./llama-cli --list-devices
```

The model pages use `CUDA0` as an example. Replace it with your verified engine device ID; an engine device index need not match the NVIDIA index. Get the exact Hugging Face revision and expected SHA256 from the model file details, then verify with `Get-FileHash -Algorithm SHA256` or `sha256sum` before starting. SHA256 verifies file integrity against the published digest, not publisher trust. Record driver, engine, model revision, placement, peak dedicated VRAM, free RAM, cold/warm timings, throughput and whether output was correct. Laptop testing uses AC power and ordinary cooling. Stop on OOM, repeated paging, a driver reset, unstable heat or no visible GPU buffers. Reduce context or move to the smaller model; do not disable validation or rely on swap. Rollback means close only the test process and keep the original profile, paths, policies and GPU driver unchanged.
