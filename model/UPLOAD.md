# Publishing the pack to Hugging Face

**Status: uploaded 2026-12-06** to `looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3` (private, not gated), commits
`87e6148` (card), `42d194c` (licence), `a4780c1` (checksums), `405c6c7` (pack). The Hub reports the file as
38 071 502 743 bytes with LFS/xet oid `9853a63c06722dd7d2e62d87670207d07086fcbb4b5f54b91280cd7caffa0733`, which is
the SHA256 of the local pack, so the bytes on the Hub are the bytes this repository describes. The commands below
stay as the reproducible record and as the way to publish a future version.

Current Hub rules (checked 2026-12-06, docs.huggingface.co):

| Limit | Value |
|---|---|
| Single file | recommended under 200 GB (older docs say 20 GB); 38.07 GB is inside the recommendation |
| Repository size | no per-repo cap for models; usage counts against the account's storage |
| Free account | **private storage 100 GB**, public storage best effort; 38 GB fits a private repo, and a public one is not metered the same way |
| Files per repository | under 100k recommended; this repository needs 5 |
| Paid storage | not needed and not purchased |

Resumable upload is built into the official client: with `hf_xet` installed (the default), `hf upload` streams,
chunks, deduplicates and retries, and **re-running the same command resumes** - committed files are skipped and
uploaded chunks are deduplicated, with no local state. That is the supported way; do not use a browser upload.

## 1. Authenticate

```powershell
pip install -U huggingface_hub
hf auth login          # paste a write token from https://huggingface.co/settings/tokens
```

## 2. Create the repository and upload

The pack is one file plus the card, the licence and the checksums:

```powershell
$repo = "looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3"
hf repo create $repo --repo-type model --private      # or omit --private for a public card
hf upload $repo . . --repo-type model --commit-message "Add the Ada v3 pack and model card"
```

`hf upload <repo> <local folder> <path in repo>` uploads everything in this folder: `README.md` (the model card),
`LICENSE` (Apache-2.0), `SHA256SUMS`, and `Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt`. Run it from a folder that contains
the pack; the pack is 38 071 502 743 bytes, SHA256
`9853a63c06722dd7d2e62d87670207d07086fcbb4b5f54b91280cd7caffa0733`.

If the upload is interrupted, run the same command again. Progress is printed as Preparing / Uploading / Committing.

## 3. Verify after upload

```powershell
hf download $repo Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt --local-dir .\check
Get-FileHash .\check\Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt -Algorithm SHA256
```

The hash must match `SHA256SUMS`. A partial `.incomplete` download must never be renamed by hand.

## 4. Keep the two repositories consistent

The card points at the engine release
`https://github.com/zefstones/gpu-inference-lab/releases/tag/engine-v1` and at the research repository. If the engine
archive changes, publish a new tag and update the card in the same commit as the code.
