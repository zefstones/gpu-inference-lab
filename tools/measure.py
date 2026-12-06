#!/usr/bin/env python3
"""One-request TTFT / prefill / decode measurement against a running router.

    python tools/measure.py --model Qwen4-BALANCED --tokens 128
    python tools/measure.py --prompt-file README.md        # long prompt
    python tools/measure.py --json                        # machine-readable

Only the standard library is used. The numbers are client-side wall-clock values over a streaming
response, so they include network and Python overhead (a few ms); the engine's own timings are printed
as well when the server sends them, and those are the ones to compare with BENCHMARKS.md.
"""
import argparse, json, sys, time, urllib.request

def stream(url, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    started = time.monotonic()
    first, stamps, text, timings, usage = None, [], [], None, None
    with urllib.request.urlopen(req, timeout=timeout) as response:
        for raw in response:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                chunk = json.loads(payload)
            except ValueError:
                continue
            if chunk.get("usage"):
                usage = chunk["usage"]
                timings = usage.get("timings") or chunk.get("timings")
            for choice in chunk.get("choices", []):
                piece = (choice.get("delta") or {}).get("content")
                if piece:
                    now = time.monotonic()
                    first = first if first is not None else now
                    stamps.append(now)
                    text.append(piece)
    ended = time.monotonic()
    return dict(first=first, ended=ended, stamps=stamps, text="".join(text), timings=timings, usage=usage, started=started)

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", default="http://127.0.0.1:18246")
    parser.add_argument("--model", default="Qwen4-BALANCED")
    parser.add_argument("--tokens", type=int, default=128)
    parser.add_argument("--prompt", default="Write a Python function that merges two sorted lists.")
    parser.add_argument("--prompt-file", help="use this file's text as the prompt (for long-context runs)")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--json", action="store_true", help="print one JSON object instead of a report")
    parser.add_argument("--timeout", type=float, default=1800)
    args = parser.parse_args()
    prompt = open(args.prompt_file, encoding="utf-8").read() if args.prompt_file else args.prompt
    body = dict(model=args.model, max_tokens=args.tokens, temperature=args.temperature, stream=True,
                stream_options=dict(include_usage=True),
                messages=[dict(role="user", content=prompt)])
    run = stream(args.base.rstrip("/") + "/v1/chat/completions", body, args.timeout)
    stamps = run["stamps"]
    decode_s = (stamps[-1] - stamps[0]) if len(stamps) > 1 else 0.0
    result = dict(model=args.model, prompt_chars=len(prompt), generated_tokens=len(stamps),
                  ttft_s=round(run["first"] - run["started"], 3) if run["first"] else None,
                  decode_tokens_per_s=round((len(stamps) - 1) / decode_s, 1) if decode_s > 0 else None,
                  wall_s=round(run["ended"] - run["started"], 2),
                  server_timings=run["timings"], usage=run["usage"])
    if run["usage"] and run["usage"].get("prompt_tokens") and run["first"]:
        prefill_s = run["first"] - run["started"]
        result["prompt_tokens"] = run["usage"]["prompt_tokens"]
        result["prefill_tokens_per_s_approx"] = round(run["usage"]["prompt_tokens"] / prefill_s, 1) if prefill_s > 0 else None
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print(f"model              {result['model']}")
    print(f"prompt             {result['prompt_chars']} chars" + (f" / {result.get('prompt_tokens')} tokens" if result.get('prompt_tokens') else ""))
    print(f"generated          {result['generated_tokens']} tokens")
    print(f"TTFT               {result['ttft_s']} s")
    if result.get("prefill_tokens_per_s_approx"):
        print(f"prefill (approx)   {result['prefill_tokens_per_s_approx']} tok/s")
    print(f"decode             {result['decode_tokens_per_s']} tok/s")
    print(f"wall               {result['wall_s']} s")
    if result["server_timings"]:
        print("server timings     " + json.dumps(result["server_timings"]))
    print("\nClient-side values. Compare with BENCHMARKS.md only for the same model alias, context and drafting depth.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
