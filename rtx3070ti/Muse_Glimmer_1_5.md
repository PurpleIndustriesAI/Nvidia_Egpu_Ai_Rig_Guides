# Muse Glimmer 1.5: Dense model offload experiment

[Muse Glimmer 1.5](https://research.meta.ai/blog/muse-glimmer-1-5) is a dense 30B model. [Unsloth UD-IQ3_XXS](https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF/blob/main/Muse-Glimmer-1.5-30B-UD-IQ3_XXS.gguf) is 13.1 GB; the [smallest listed pack](https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF/tree/main) is 10.7 GB before runtime overhead. It will not fully fit on either RTX 3070 Ti form factor. Use a healthy SSD with 30 GB free, at least 32 GiB system RAM as a planning target, and preferably 64 GiB if other apps are still open. The desktop and laptop have the same capacity constraint and can yield different speeds. On Ampere use compatible GGUF or INT4 rather than assuming Blackwell NVFP4 behavior. [Meta deployment guide](https://dev.meta.ai/docs/muse-glimmer/deploy).

Follow [shared setup](README.md) and use the reviewed engine with Muse support. Keep the first trial text only. Put the verified file in `./models`, and do not use the Qwen `--cpu-moe` flag on dense Muse.

## Table of contents

* [Windows](#windows)
* [Linux](#linux)
* [Shared setup](README.md)

## Windows
```powershell
.\llama-cli.exe -m .\models\Muse-Glimmer-1.5-30B-UD-IQ3_XXS.gguf --device CUDA0 --fit on --fit-target 1536 -c 4096 -b 256 -ub 128 -n 128 -st -p "Input: Test A passed; test B failed. Return only JSON with passed and failed."
```

## Linux
```sh
./llama-cli -m ./models/Muse-Glimmer-1.5-30B-UD-IQ3_XXS.gguf --device CUDA0 --fit on --fit-target 1536 -c 4096 -b 256 -ub 128 -n 128 -st -p 'Input: Test A passed; test B failed. Return only JSON with passed and failed.'
```

Pass only if placement, output and latency are independently checked, without sustained paging. If it fails, try 2048 context once or use [Qwen3 8B](Qwen3_8B.md). If you must test vision or a speculative drafter, use a larger separately approved GPU and verify each added component. Close only the test CLI to roll back. Muse benchmark scores are not this quant's accuracy or this GPU's speed. Native loading and inference were not run.
