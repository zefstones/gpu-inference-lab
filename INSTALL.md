# Install and first run

This is the path that was actually executed on the test machine. Where something was not executed,
it says so.

## Supported hardware

| | |
|---|---|
| Tested | NVIDIA RTX 4060 Ti 16 GB (Ada, `sm_89`), Ryzen 7 7800X3D, 32 GB DDR5, Windows — 16 GB VRAM is the constraint the whole configuration is built around |
| Expected to work, not tested by us | other 16 GB Ada cards (4060 Ti Super, 4070 Ti Super 16 GB); more VRAM only makes the expert cache larger |
| Not supported | cards under 16 GB, `sm_86` and older without a rebuild, every non-NVIDIA backend |

No security feature has to be disabled: no UAC off, no antivirus exclusion, no Secure Boot change.

## Dependencies

* **Windows** with the Visual Studio C++ build tools (we used MSVC 14.44), CMake and Ninja.
* **CUDA 13.0** (`nvcc` V13.0.88 in our build) and a driver new enough for it.
* **Python 3.11+** for the converter and the measurement script (we used 3.14.7 in a venv).
* **~40 GB free disk** for the converted pack, plus the source GGUF while converting.
* **32 GB RAM** — the pack keeps experts in page-locked host memory; less RAM changes placement
  and speed, and the shipped figures no longer apply.

## 1. Get the engine

```sh
git clone https://github.com/jesdga95/basalt.git
cd basalt
git checkout f6b27767fd4d04d6336fcb8596477fc5be25007d   # the base our patches were made against
```

Engine version at that commit: **0.5.7**. Patches were verified to apply cleanly to exactly this
tree; on `main` they may apply with offsets or fail.

```sh
# from this package
sh tools/apply-patches.sh /path/to/basalt     # or apply files by hand, see patches/README
```

Two patches are the reason this build exists (grammar control tokens, nested tool-key order); the
RAM-guard one is optional and only changes the host-memory thresholds; the converter one is needed
only if you convert Qwen4 yourself.

## 2. Build

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_CUDA_ARCHITECTURES=89 -DBASALT_MODELS=qwen4exp -DBUILD_TESTING=OFF
cmake --build build --target basalt --parallel 2
```

`-DCMAKE_CUDA_ARCHITECTURES=89` is the Ada target. `-DBASALT_MODELS=qwen4exp` keeps the build to
this model family. A clean build takes tens of minutes; only the four patched translation units
rebuild after applying the patches.

## 3. Get the weights

The weights are **not** in this package (size and licence). Qwen4-35B-A3B is **Apache-2.0**.

```sh
# the 4-bit UD-Q4_K_XL GGUF this work used (two shards, ~36 GB download)
hf download unsloth/Qwen4-35B-A3B-GGUF Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf --local-dir models
hf download unsloth/Qwen4-35B-A3B-GGUF Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf --local-dir models
```

Convert with the engine's own converter (the command we ran, paths adjusted):

```sh
python tools/convert/convert.py \
    --gguf models/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf \
    --compat-bf16 --no-vision \
    --name "Qwen4-35B-A3B UD-Q4_K_XL" --out models/Qwen4-v3.basalt
```

The MTP drafter (needed for `--spec > 0`) is fetched with `tools/convert/mtp_fetch.py fetch --out mtp-src`
followed by `verify`, then folded in with `--mtp-source mtp-src` on the same command. Our vision
section came from the published NVFP4 pack through the converter's `--sections-from` path; without
it, drop `"vision"` from the profile and the text profiles still work.

If you only want to run, [`jesdga/Qwen4-35B-A3B-Basalt`](https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt)
publishes a ready pack (different quantisation, its own numbers) — our figures do not transfer to it.

## 4. Run

Copy `configs/router.example.json` next to the engine, point `model` at your pack, and:

```sh
./build/basalt serve --config router.json
# http://127.0.0.1:18246/v1/models
```

`configs/profiles.md` explains what each of the seven profiles is for. Start with `Qwen4-BALANCED`
(32K, `k8v4`, `spec 8`); drop to `--spec 0` if you want the lowest-variance decode numbers.

## 5. Reproduce a measurement

```sh
python tools/measure.py --model Qwen4-BALANCED --tokens 128
```

It prints TTFT, prefill tok/s, decode tok/s and the timings the engine reports. `BENCHMARKS.md`
lists the exact configurations the published rows used; without the same context, KV format and
drafting depth, your numbers will differ, especially on another card.

## 6. Uninstall / rollback

Nothing is installed system-wide. Delete the engine build directory, the converted pack and the
`models/` directory. If you applied `patches/003-host-memory-thresholds.patch`, reverse it with
`git apply --reverse` before rebuilding; the default engine behaviour is the unpatched one.

## What was not verified

**This package has not been built from scratch.** The build, the patches and the run loop were
verified in our working tree, not by applying this package to a clean clone. The patch hunks were
checked with `git apply --check` against commit `f6b2776`, which is weaker than a build. Treat this
file as the path that worked for us, not as a tested automation.

The build and the run loop were verified on the machine described above only. No other GPU model,
driver version, Windows build or Linux system was tested by us. The converter path for the vision
section was executed once, on the pack that came with it; treat it as a recipe, not a tested
automation.
