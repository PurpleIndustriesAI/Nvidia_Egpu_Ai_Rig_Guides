# Qwen3 8B: Start here on 8 GiB

Use the official [Qwen3 8B GGUF model card](https://huggingface.co/Qwen/Qwen3-8B-GGUF) and [Q4_K_M file](https://huggingface.co/Qwen/Qwen3-8B-GGUF/blob/main/Qwen3-8B-Q4_K_M.gguf), 5.03 GB. The intended test is one request at 4096 context, with 16 GiB system RAM or more and 15 GB free SSD. Close competing GPU apps before testing. This is a good candidate to fit on the GPU, not a guarantee. The 8 GiB desktop and laptop cards have distinct power and thermals; follow the [shared setup](README.md) for identification, exact file verification and measurement.

In the extracted engine folder, use the version and CUDA device checks from the shared setup, put the verified GGUF in `./models`, and run:

## Table of contents

* [Windows](#windows)
* [Linux](#linux)
* [Shared setup](README.md)

## Windows
```powershell
.\llama-cli.exe -m .\models\Qwen3-8B-Q4_K_M.gguf --device CUDA0 -ngl 99 -c 4096 -n 128 -st -p "/no_think Reply with exactly READY."
```

## Linux
```sh
./llama-cli -m ./models/Qwen3-8B-Q4_K_M.gguf --device CUDA0 -ngl 99 -c 4096 -n 128 -st -p '/no_think Reply with exactly READY.'
```

Pass: exact `READY`, successful GPU layer allocation in logs, one correct structured output fixture and repeatable latency. `/no_think` is supported by the upstream chat format; it is not a correctness guarantee. Also use a grounded factual fixture, for example extracting run A as loaded and run B as failed from two explicit input lines. Fail on OOM, unexpected CPU only placement, sustained paging or incorrect output. For OOM, close other GPU apps and try 2048 context; if still short, let a documented fit policy offload some layers or choose a smaller variant. Stop the CLI to roll back; no server is started. Guide and command syntax were reviewed; native inference on this GPU was not run.
