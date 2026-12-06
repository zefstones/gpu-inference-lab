# Release notes - portable engine, v1 (2026-12-06)

First public package of the Qwen4-35B-A3B Ada setup: the production engine build, its Python server, the seven
profiles, the launcher and the guard, with the model pack published separately on Hugging Face.

## What is in the archive

```
gpu-inference-lab-engine-win-x64-cuda13-v1/
  bin/basalt.exe                 engine, Basalt 0.5.7, sm_89, grammar fixes 001 + 002
  serve/  tools/                 the Python server the binary launches (MIT, upstream)
  router.json                    seven profiles, relative paths, port 18246
  profiles/                      two expert-placement files
  start.ps1  setup.ps1  guard.py launcher, one-time setup, resource guard
  opencode.json                  OpenCode provider entry for the local endpoint
  README.md  DEPENDENCIES.md  LIMITATIONS.md  ATTRIBUTION.md
  LICENSES/                      MIT, Apache-2.0, third-party notices
  checksums/SHA256SUMS           186 files
  models/                        put the .basalt pack here
```

## Engine binary

* `bin/basalt.exe`, SHA256 `a12f95b35993d6b519748a3d3c8dd46caf03f5516c569712685ca441efe123bc`,
  127 262 720 bytes, built 2026-12-06 from Basalt base commit
  `f6b27767fd4d04d6336fcb8596477fc5be25007d` with two grammar patches: our control-token fix and the adapted
  upstream PR #1426 (nested tool-call keys). Provenance in `ATTRIBUTION.md`.
* This is the same source line as the production build on the reference machine. Two builds come from it: this one,
  and `basalt-ram3072.exe`, which differs only in a compile-time 3072 MiB RAM floor. Here the floor is a runtime
  option of `guard.py`, so one binary serves every setting.

## What was actually run on the package

Verified on the reference machine (RTX 4060 Ti 16 GB, Ryzen 7 7800X3D, 32 GB, Windows 11, driver 616.64), from a
**copy of this archive in a separate folder**, on port 18247 so the running production router was not touched:

| Check | Result |
|---|---|
| Archive extracted whole, launcher finds its own paths | pass - `start.ps1` resolved `bin\`, `profiles\` and the pack without any path from the build machine |
| Config generation (pack path, port, absolute profile paths, seven hardlinks) | pass - `runtime\router.active.json` written without BOM, seven names, one inode each |
| Server start and profile publication | pass - `/v1/models` returned **7** profiles with the expected `n_ctx` (16 384 / 32 768 / 262 144 / 524 288 / 786 432 / 1 048 576 / 32 768) and modalities (text+image on FAST and BALANCED, text on the rest) |
| Resource guard | pass - limits logged (RAM 3072 MiB floor, commit 85%, GPU 80 C), process tree stopped on shutdown, VRAM back to desktop level |
| One short generation, `Qwen4-FAST` | pass - 31-token prompt, 24 tokens out, 63.6 tok/s decode, 10 of 12 drafts accepted |
| Tool calling under grammar, `Qwen4-FAST` | pass - `finish_reason=tool_calls`, `get_weather({"city":"Berlin"})`, arguments parse as JSON, 23 of 25 drafts accepted |
| Pack integrity | pass - 38 071 502 743 bytes, SHA256 `9853a63c...daffa0733`, matches the model card |

Guard log of that run: `verification/guard-20261206-182219.log` in the research repository.

Two defects were found by this run and fixed before packaging: the generated config carried a UTF-8 BOM the server
refuses, and the seven profiles originally pointed at one file name, which the server rejects because a file name
identifies a model. The launcher now hardlinks the pack once per profile (NTFS, same volume, no copy).

## What was not run

* No other GPU, driver, Windows build or CPU. No 12 GB or 24 GB card.
* No profile beyond 16K from this archive: `Qwen4-BALANCED`, `Qwen4-LONG`, the ULTRA profiles and
  `Qwen4-HYBRID-32K` publish correctly and were exercised in the research phase through the production router, but
  not from this package. Loading 1M from a fresh folder is untested.
* No long-running stability test of this launcher (hours of idle/unload cycles, session parking at 512K).
* No Windows Sandbox run: Sandbox has no CUDA, so GPU inference cannot be verified there, and the archive's offline
  checks (completeness, paths, config, engine launch, dependency resolution) were done directly in the separate
  portable folder instead.
* No antivirus or SmartScreen pass: the binary is unsigned. Verify `checksums/SHA256SUMS` and the pack's SHA256.

## Upgrading from the research setup

No migration: this is the same pack and the same engine line. Differences that matter:
the archive carries no absolute paths, `Qwen4-BALANCED` uses MTP depth 3 (the depth measured best on all four prompt
classes; the production router briefly used 8 with an experimental draft vocabulary that is not shipped), and the RAM
floor is a launcher option instead of a second binary.

## Checksums

`checksums/SHA256SUMS` covers the 186 files in the archive (not itself). Verify after unpacking:

```powershell
Get-Content .\checksums\SHA256SUMS | ForEach-Object {
    $hash, $path = $_ -split '  ', 2
    $actual = (Get-FileHash -LiteralPath (Join-Path '.' $path) -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $hash) { "MISMATCH $path" }
}
```
