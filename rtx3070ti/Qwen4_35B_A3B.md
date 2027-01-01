# Qwen4 35B A3B: Hybrid test, not fully on GPU

[Official model card](https://huggingface.co/Qwen/Qwen4-35B-A3B): about 3B active parameters per token does not make this a 3B download. Download only the three original `Q4_K_M` files from the [pinned ggml file tree](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF/tree/3491e7cd686ae33d406931faf76db98fc6cb9c06), about 33 GB combined. Keep all shards in `./models`. Follow the [shared setup](README.md) with 64 GiB system RAM and 60 GB free SSD recommended. This is for one 8 GiB desktop, laptop or desktop card in an eGPU enclosure; host memory and link speed matter and there is no measured result here.

Use a [llama.cpp build supporting Qwen4](https://github.com/ggml-org/llama.cpp/releases/tag/b13489), verify device and file hashes, then use CPU experts, one request and 4096 context. Keep the initial vision and speculative sidecars out of the test.

## Table of contents

* [Windows](#windows)
* [Linux](#linux)
* [Shared setup](README.md)

## Windows
```powershell
$model = ".\models\Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf"
.\llama-cli.exe -m $model --device CUDA0 --cpu-moe --fit on --fit-target 1536 -c 4096 -b 256 -ub 128 -n 128 -st -p "Input: Run A loaded. Run B failed. Return only JSON with loaded_run and failed_run."
```

## Linux
```sh
model='./models/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf'
./llama-cli -m "$model" --device CUDA0 --cpu-moe --fit on --fit-target 1536 -c 4096 -b 256 -ub 128 -n 128 -st -p 'Input: Run A loaded. Run B failed. Return only JSON with loaded_run and failed_run.'
```

Pass only when the model returns a parseable object with values A and B in the right keys, the engine shows real GPU allocation, and measured warm latency and available memory are acceptable. `--fit-target 1536` is a VRAM margin in MiB, not a fit guarantee. Compare a CPU reference with `--device none -ngl 0 --fit off` and omit `--cpu-moe` in that reference. On pressure, use 2048 context and smaller batches or switch back to Qwen3. Do not use a pagefile as a RAM replacement. Exit the test CLI to roll back. Native model loading, GPU use and throughput on a 3070 Ti were not tested.
