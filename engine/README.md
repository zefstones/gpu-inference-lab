# Qwen4-35B-A3B on one 16 GB Ada card - portable engine

A ready-to-run Windows package for **Qwen4-35B-A3B UD-Q4_K_XL** on the **Basalt** engine, tuned for one
consumer NVIDIA Ada card: seven profiles from 16K to 1M context, all served by one OpenAI-compatible endpoint on
`127.0.0.1`. Nothing has to be compiled or converted: the engine binary, the server, the router configuration, the
expert placement and the seven profiles are in this folder.

What this is **not**: it is not a model we trained, and it is not a universal GGUF. The weights are a Basalt-format
pack converted from the published Qwen4 quantisation, with Qwen4's own MTP head and vision tower
(see `ATTRIBUTION.md`). The engine is Basalt 0.5.7 with our fixes and the server tree that ships with it.

Measured on: RTX 4060 Ti 16 GB, Ryzen 7 7800X3D, 32 GB DDR5, NVMe SSD, Windows 11, driver 616.64. Nothing here is
verified on another card, another driver or another operating system. Another machine is an experiment, not a
supported configuration.

## What you need

| Item | Requirement |
|---|---|
| GPU | NVIDIA Ada, 16 GB VRAM (RTX 4060 Ti 16 GB is the measured card), driver with CUDA 13 support (616.64 measured) |
| RAM | 32 GB. The engine reserves 6 GiB of it for itself and the guard stops the server below 3 GiB free |
| Disk | ~45 GB free for the pack, plus up to 16 GB for parked 512K conversations |
| OS | Windows 11 x64 |
| Software | CUDA 13.0 runtime libraries (`cublas64_13.dll`, `cublasLt64_13.dll`), Microsoft VC++ 2015-2022 x64 redistributable, Python 3.12 or newer |
| Pagefile | System-managed. Do not disable it: the engine's host-memory reserve relies on the commit limit |

Details, download links and the optional temperature sensor: `DEPENDENCIES.md`.

## Quick start

1. **Download the model pack** `Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt`
   (38 071 502 743 bytes, SHA256 `9853A63C06722DD7D2E62D87670207D07086FCBB4B5F54B91280CD7CAFFA0733`) from
   `https://huggingface.co/zefstones/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3` into `models\`.
   Verify it (PowerShell):

   ```powershell
   Get-FileHash .\models\Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt -Algorithm SHA256
   ```

   A different hash means a broken download: download it again rather than running it.

2. **Unpack the engine archive** `gpu-inference-lab-engine-win-x64-cuda13-v1.zip` from the GitHub release into a
   folder of your choice. Keep the folder layout: `bin\basalt.exe` finds `serve\` next to itself.

3. **One-time setup** (needs network, installs nothing system-wide):

   ```powershell
   .\setup.ps1
   ```

   It creates `runtime\venv` and installs `requirements.txt` there. If Python 3.12+ is not on `PATH`, install it
   from python.org or `winget install Python.Python.3.12` first.

4. **Start the engine**:

   ```powershell
   .\start.ps1
   ```

   The pack is taken from `models\`, or `-Model D:\path\to\pack.basalt`, or `$env:QWEN4_PACK`. The launcher prints
   the resolved paths, the guard limits and the profile list, then serves `http://127.0.0.1:18246/v1` in the
   foreground. Ctrl+C stops it.

5. **Connect a client.** OpenCode: copy `opencode.json` into your OpenCode config folder and pick
   `qwen4-local/Qwen4-FAST`. Any OpenAI-compatible client:

   ```powershell
   curl.exe http://127.0.0.1:18246/v1/models
   curl.exe http://127.0.0.1:18246/v1/chat/completions -H "Content-Type: application/json" `
     -d '{\"model\":\"Qwen4-FAST\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello in five words.\"}],\"max_tokens\":32}'
   ```

   A request swaps models: the engine loads one profile at a time, on first use, and unloads it after
   `idle-unload` seconds of silence.

## The seven profiles

All seven are the **same physical pack**; context, KV cache type, MTP depth and vision are launch settings, not model
copies. RAM and VRAM cost grows with context, not with the number of profiles.

Everyday profiles, measured end to end:

| Profile | Context | KV | MTP | Vision | Measured (this machine) | Use it for |
|---|---:|---|---:|---|---|---|
| `Qwen4-FAST` | 16 384 | int8 | 2 | dynamic | 99.6 tok/s decode (code), 99.5 (JSON), 91.5 (Russian prose) | short tasks, maximum speed |
| `Qwen4-BALANCED` | 32 768 | k8v4 | 3 | dynamic | 114.3 tok/s decode (JSON), 102.3 (agentic) | everyday work, images |
| `Qwen4-LONG` | 262 144 | k8v4 | 4 | off | 42.1 tok/s on a 261 916-token prompt (39.2 with MTP off) | long documents |

Long context, verified but not cheap:

| Profile | Context | KV | MTP | Measured (this machine) | Caveat |
|---|---:|---|---:|---|---|
| `Qwen4-ULTRA-512K` | 524 288 | k8v4 | 0 | cold 523 710 tokens: 233.89 s (prefill 2 381.5 tok/s, decode 42.9); state saved 5.01 GB in 2.43 s, restored in 1.47 s, repeat 17.54 s | the only long profile with disk state; a repeat is a real reload, not a bit-exact replay |
| `Qwen4-HYBRID-32K` | 32 768 | k8v4 | 2 | 74.3 tok/s decode, 18.91 s full tool audit; peak VRAM 12 266 MiB | hybrid expert placement; needs the second profile file in `profiles\` |

Experimental, published with their failures:

| Profile | Context | KV | MTP | Measured (this machine) | Caveat |
|---|---:|---|---:|---|---|
| `Qwen4-ULTRA-768K` | 786 432 | q4_0 | 0 | cold 785 904 tokens: prefill 2 290.5 tok/s, decode 36.5 tok/s, 354.58 s | tool-call delivery errors were seen on this profile; a short universal reminder in the prompt is what made it pass. No reliability promise |
| `Qwen4-ULTRA-1M` | 1 048 576 | q4_0 | 0 | cold 1 048 045 tokens: prefill 2 043.3 tok/s, decode 30.8 tok/s, 525.25 s | same caveat, plus one case where a repeat differed in a single character. Treat repeats as new computations |

Speeds are not portable: they are single-machine medians or single runs, and they fall as context grows. The
measurement conditions are in the research repository, `BENCHMARKS.md`.

## What protects the machine

`start.ps1` runs the server under `guard.py` (standard library only, no service, no system change):

* free physical RAM below **3072 MiB** stops the engine (`--ram-stop-mib`);
* commit charge at **85%** of the commit limit stops it;
* any GPU at **80 C** stops it (`--gpu-temp-c`);
* inside the engine, `router.json` reserves 6144 MiB of host RAM, 2304 MiB of VRAM and one slot
  (`parallel: 1`), because a second concurrent request does not fit this card.

Logs land in `logs\<timestamp>\` (`guard.log`, `engine.log`, `status.json`). Two things do live outside this folder:
`runtime\` holds the generated config and the seven hardlinks to your pack (same disk, one file, no copies), and the
engine keeps its own log in `%USERPROFILE%\.cache\basalt\`. Parked 512K conversations go to `sessions\` here.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `The code execution cannot proceed because cublas64_13.dll was not found` | CUDA 13 runtime is missing, or it is not on `PATH`. Install CUDA Toolkit 13.0, or pass `-CudaBin "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.0\bin"` |
| `VCRUNTIME140_1.dll was not found` | Install the Microsoft VC++ 2015-2022 x64 redistributable (`winget install Microsoft.VCRedist.2015+.x64`) |
| `Python packages are missing` | Run `.\setup.ps1` (needs network) |
| `refused to start: free RAM ... below the 3072 MiB floor` | Close what is using memory, or lower `-RamStopMib` knowingly. The engine cannot run a 38 GB pack with a starved host |
| `stopping: commit charge ... reached the 85% ceiling` | The pagefile is too small or other programs hold commit. Do not disable the pagefile |
| `CUDA error: out of memory` when a profile loads | Another process holds VRAM. Check `nvidia-smi`; `Qwen4-ULTRA-*` needs nearly the whole card |
| Port 18246 is busy | `.\start.ps1 -Port 18247`, and point the client at the same port |
| First token takes minutes on 768K/1M | Expected: prefill of a full window is hundreds of seconds on this card |

## Removing it

Stop the server (Ctrl+C), delete the folder, and delete the pack. `runtime\venv` and `logs\` live inside the folder,
so nothing is left behind. No registry entry, service, scheduled task or system setting is created. If you installed
Python, CUDA or the VC++ redistributable for this, remove them through Apps & Features as usual.

## Provenance, licence, limits

* `ATTRIBUTION.md` - what came from Qwen4, Unsloth, Basalt and what is ours.
* `LICENSES\` - MIT (Basalt, this launcher), Apache-2.0 (Qwen4 weights, Unsloth quantisation, the pack), third-party
  notices.
* `LIMITATIONS.md` - what was measured, what was not, and what we do not promise.
* The model pack's own page: `https://huggingface.co/zefstones/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3`.
* Research repository: `https://github.com/zefstones/gpu-inference-lab`.
