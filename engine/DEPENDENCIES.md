# Dependencies

Everything the package needs, where it comes from, and how to install it the normal way. The archive ships no
graphics driver, no CUDA library and no Visual C++ runtime: those are installed from their publishers, on purpose.

## Included in the archive

| Component | Why | Licence |
|---|---|---|
| `bin\basalt.exe` | The engine (Basalt 0.5.7, build target `sm_89`, our grammar fixes included) | MIT, (c) 2026 Jesus Gulfo |
| `serve\` | The Python server the binary launches: OpenAI/Anthropic/Responses endpoints, router, vision, sessions | MIT, same project |
| `tools\` | Python modules the server imports (GGUF readers, model helpers) | MIT, same project |
| `router.json`, `profiles\*` | Seven profiles, expert placement | MIT, ours |
| `start.ps1`, `setup.ps1`, `guard.py`, `opencode.json` | Launcher, environment setup, resource guard, client config | MIT, ours |
| `requirements.txt` | Pinned Python packages the server imports | see each package below |

## Required, installed by you

| Dependency | Version measured | Why | Install |
|---|---|---|---|
| NVIDIA driver | 616.64 | CUDA 13 user-mode driver, `nvidia-smi` | Windows Update or nvidia.com |
| CUDA Toolkit runtime | 13.0 (V13.0.88) | `cublas64_13.dll`, `cublasLt64_13.dll` are imported by `basalt.exe` | `winget install Nvidia.CUDA` or developer.nvidia.com/cuda-downloads (the toolkit, not the driver). CUDA 12 libraries are named differently and will not load |
| Visual C++ 2015-2022 x64 redistributable | 14.44 | `MSVCP140.dll`, `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll` | `winget install Microsoft.VCRedist.2015+.x64` |
| Python | 3.12 - 3.14 (3.14.7 measured) | runs `serve\` and `guard.py` | python.org or `winget install Python.Python.3.12`; tick "Add python.exe to PATH" |
| Pagefile | system-managed | the engine's 6 GiB host reserve is spent inside the commit limit | leave Windows' default; do not disable |

`start.ps1` prepends the CUDA `bin` folder to `PATH` **for its own process only** and does not modify the system
`PATH`, the registry, the pagefile or any security setting. If CUDA is installed elsewhere, pass `-CudaBin <folder>`.

## Python packages (installed into `runtime\venv` by `setup.ps1`)

| Package | Pin | Needed for |
|---|---|---|
| numpy | 2.5.3 (Python >= 3.12) | tensor plumbing in the server |
| jinja2, markupsafe | 3.1.6, 3.0.3 | chat templates |
| regex | 2026.9.10 | prompt handling |
| pyyaml | 6.0.3 | config reading |
| tqdm | 4.70.1 | progress reporting |
| pillow | 12.3.0 | images for the vision profiles |
| pypdf | 7.0.1 | PDF input |
| psutil | 7.2.2 | the server's own process view (the guard needs nothing but the standard library) |

All are permissively licensed (BSD/MIT/Apache-2.0/PSF); `pip` reports each one's licence.

## Optional: CPU temperature

GPU temperature is read from `nvidia-smi`, which the driver already provides. **CPU temperature is not part of this
package.** The engine's own protection needs no CPU sensor; a CPU sensor is only useful if you want the machine to
stop on CPU heat as well, and that requires a kernel driver (for example PawnIO with a LibreHardwareMonitor-style
sensor), which some anti-cheat and security products block.

If you want it: install and trust it yourself, keep it entirely outside this folder, and note that this package will
not install, load or configure it. Without it you get GPU temperature, VRAM, RAM and commit limits - which is what
the published measurements were made with.

## Not shipped, on purpose

* **No weights.** The 38 GB pack is downloaded from Hugging Face; see the model card.
* **No CUDA or driver DLLs.** NVIDIA's EULA allows redistributing some CUDA libraries, but shipping a copy would
  tie this package to one CUDA build and hide a missing driver. Installing the toolkit is the supported path.
* **No VC++ runtime DLLs.** Microsoft's redistributable is the supported path.
* **No Python runtime.** A virtual environment from your own interpreter is the supported path.
