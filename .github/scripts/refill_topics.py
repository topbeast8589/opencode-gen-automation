#!/usr/bin/env python3
import os, re, sys, json, time, random, urllib.request, urllib.error
from difflib import SequenceMatcher

PENDING, DONE = "topics.txt", "done.txt"
COUNT = int(os.environ.get("COUNT") or 10)
MIN_PENDING = int(os.environ.get("MIN_PENDING") or 6)
FORCE = (os.environ.get("FORCE") or "false").lower() == "true"
MODEL = os.environ.get("GROQ_MODEL") or "openai/gpt-oss-20b"
KEY = os.environ["GROQ_API_KEY"]
URL = "https://api.groq.com/openai/v1/chat/completions"
DEADLINE = time.time() + 300  # whole script gets 5 minutes
THINK_OFF = json.loads(os.environ.get("LLM_EXTRA") or "{}")

CATEGORIES = [
    "human body and biology", "space and astronomy", "extreme temperatures",
    "ocean and deep sea", "animals and insects", "physics and forces",
    "earth and weather", "chemistry and materials", "health and medicine",
    "everyday objects pushed to extremes",
]
STOP = set("what if you your a an the to of in on at for and or is are was were be "
           "would will could can happen happens suddenly just only one all into from "
           "with by it its that this as than then there their they them".split())

def read_lines(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [l.strip() for l in f.read().replace("\r", "").split("\n") if l.strip()]

def question_of(line):
    parts = [p.strip() for p in line.split(" | ")]
    if len(parts) > 1 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", parts[0]):
        parts = parts[1:]
    return parts[0]

def toks(q):
    return {w for w in re.findall(r"[a-z0-9°]+", q.lower()) if w not in STOP}

def similar(a, b):
    ta, tb = toks(a), toks(b)
    if ta and tb and min(len(ta), len(tb)) >= 3:
        if len(ta & tb) / min(len(ta), len(tb)) >= 0.6:
            return True
    na, nb = " ".join(sorted(ta)), " ".join(sorted(tb))
    return SequenceMatcher(None, na, nb).ratio() >= 0.8

def valid(q):
    return 25 <= len(q) <= 200 and q.lower().startswith("what") and q.endswith("?") and "|" not in q

def call_llm(prompt):
    base = {
    "model": MODEL,
    "temperature": 0.9,
    "max_completion_tokens": 3000,
    "reasoning_effort": "low",
    "include_reasoning": False,
    "stream": False,
    "messages": [
        {"role": "user", "content": prompt}
    ],
}
    use_extra = bool(THINK_OFF)
    for attempt in range(3):
        left = DEADLINE - time.time()
        if left < 20:
            print("Out of time budget", flush=True); return ""
        body = json.dumps({**base, **(THINK_OFF if use_extra else {})}).encode()
        req = urllib.request.Request(URL, data=body, headers={
            "Authorization": f"Bearer {KEY}",
            "Content-Type": "application/json",
            "User-Agent": "refill-topics/1.0",
        })
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=min(120, left)) as r:
                data = json.load(r)
            ch = data["choices"][0]
            text = (ch.get("message") or {}).get("content") or ""
            rt = (data.get("usage", {}).get("completion_tokens_details") or {}).get("reasoning_tokens")
            print(f"done in {time.time()-t0:.0f}s | finish={ch.get('finish_reason')} | chars={len(text)} | reasoning_tokens={rt} | think_off_sent={use_extra}", flush=True)
            print("RAW:", text[:500].replace("\n", " | "), flush=True)
            finish = ch.get("finish_reason")

            if not text.strip() or finish == "length":
                print(
                    f"Incomplete response: finish={finish}, "
                    f"reasoning_tokens={rt}",
                    flush=True
                )
            
                if attempt < 2:
                    continue
                
                return ""
            
            return text
        except urllib.error.HTTPError as e:
            err = e.read()[:300]
            print(f"API HTTP {e.code}: {err!r}", flush=True)
            if e.code in (400, 422) and use_extra:
                print("Thinking-off parameter rejected, retrying without it", flush=True)
                use_extra = False; continue
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(10); continue
            raise
        except Exception as e:
            print(f"API error after {time.time()-t0:.0f}s: {e}", flush=True)
    return ""

def parse(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    out = []
    for l in text.split("\n"):
        l = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", l.strip().strip("`*")).strip()
        if l.endswith("?"):
            out.append(re.sub(r"\s+", " ", l))
    return out

def main():
    pending, done = read_lines(PENDING), read_lines(DONE)
    print(f"pending={len(pending)} done={len(done)}")
    if len(pending) >= MIN_PENDING and not FORCE:
        print("Queue is healthy, skipping."); return
    known = [question_of(l) for l in pending + done]
    rng = random.Random(len(done) * 31 + len(pending))
    accepted = []
    for attempt in range(3):
        need = COUNT - len(accepted)
        if need <= 0:
            break
        cats = ", ".join(rng.sample(CATEGORIES, 4))
        avoid = "\n".join("- " + q for q in (known + accepted)[-80:])
        prompt = f"""Write {need + 4} new ideas for 40-second science explainer shorts, each a single question starting with "What if" or "What would happen if".
Focus on these areas: {cats}.
Each must be a vivid, concrete scenario with a surprising scientific answer. Include specific numbers or durations where it helps. No gore, no politics.
Do NOT repeat or paraphrase any of these existing topics:
{avoid or "- (none yet)"}

Output ONLY the questions, one per line, no numbering, no markdown, no extra text.
Examples:
What if Earth's gravity suddenly became twice as strong for 20 seconds?
What if you fell into a swimming pool filled with liquid nitrogen?"""
        for q in parse(call_llm(prompt)):
            if len(accepted) >= COUNT:
                break
            if not valid(q):
                print("BAD :", q[:100]); continue
            if any(similar(q, k) for k in known + accepted):
                print("DUP :", q); continue
            accepted.append(q); print("OK  :", q)
    if not accepted:
        print("::error::No valid topics produced"); sys.exit(1)
    needs_nl = False
    if os.path.exists(PENDING) and os.path.getsize(PENDING) > 0:
        with open(PENDING, "rb") as r:
            r.seek(-1, 2)
            needs_nl = r.read(1) != b"\n"
    with open(PENDING, "a", encoding="utf-8", newline="\n") as f:
        if needs_nl:
            f.write("\n")
        f.write("\n".join(accepted) + "\n")
    print(f"Added {len(accepted)} topics.")

main()