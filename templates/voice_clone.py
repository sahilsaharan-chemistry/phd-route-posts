"""Owner's voice for the reels (Chatterbox, MIT). Runs in its own venv: see README "Owner's voice".
Usage: voice_clone.py job.json   where job = {"lines": [...], "out": [wav paths]}
Env: VOICE_REF = reference wav (private: never commit it). VOICE_CACHE = folder for finished lines.
Each line is made, transcribed and compared with the script; up to 6 tries (from the 4th, sentence by sentence), best one kept, every result printed."""
import difflib, hashlib, json, os, re, shutil, subprocess, sys
import numpy as np, torch, librosa, soundfile as sf
torch.set_num_threads(int(os.environ.get("VOICE_THREADS", "2")))
REF = os.environ["VOICE_REF"]; CACHE = os.environ.get("VOICE_CACHE", "/tmp/voice_cache"); os.makedirs(CACHE, exist_ok=True)
EXAG, CFG = float(os.environ.get("VOICE_EXAG", "0.5")), float(os.environ.get("VOICE_CFG", "0.5"))  # expression; lower CFG = slower
PAUSE = os.environ.get("VOICE_PAUSE")  # seconds between sentences; unset = let the model decide
STYLE = "" if (EXAG, CFG, PAUSE) == (.5, .5, None) else f"|{EXAG}|{CFG}|{PAUSE}"

def spoken(t):
    t = t.replace("P H D route", "PhD Route").replace("P H D", "PhD").replace("four P M", "four PM")
    return re.sub(r"\bC O 2\b", "C O two", t)


def norm(t):
    from num2words import num2words
    t = re.sub(r"(\d),(?=\d{3})", r"\1", t.lower()).replace("%", " percent").replace("'", "").replace("&", " and ")
    t = re.sub(r"\d+(\.\d+)?", lambda x: " " + num2words(float(x.group()) if "." in x.group() else int(x.group())) + " ", t)
    t = re.sub(r"\b(dollars?|and)\b", " ", re.sub(r"[^a-z ]", " ", t)); t = " ".join(t.split())
    return re.sub(r"\b(\w) (?=\w\b)", r"\1", t)


def even_out(src, out, t):
    """VOICE_RATE = letters per second of speech. Keeps every line at the same speed (small changes only, pitch unchanged)."""
    rate = os.environ.get("VOICE_RATE")
    if not rate: shutil.copyfile(src, out); return
    a, sr = sf.read(src, dtype="float32"); talk = sum(e - b for b, e in librosa.effects.split(a, top_db=35)) / sr
    now = len(re.sub(r"[^A-Za-z]", "", t)) / talk; f = min(1.15, max(.78, float(rate) / now))
    print(f"speed {now:.1f} letters/s, changed x{f:.2f}: {t[:40]}", flush=True)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"atempo={f:.3f}", "-ar", str(sr), out])


def main():
    job = json.load(open(sys.argv[1])); m = asr = None; ref_e = None
    for text, out in zip(job["lines"], job["out"]):
        t = spoken(text); c = os.path.join(CACHE, hashlib.md5((t + STYLE + open(REF, "rb").read(4096).hex()).encode()).hexdigest() + ".wav")
        if not os.path.exists(c):
            if m is None:
                from chatterbox.tts import ChatterboxTTS
                from faster_whisper import WhisperModel
                m = ChatterboxTTS.from_pretrained(device="cpu"); m.prepare_conditionals(REF, exaggeration=EXAG)
                asr = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=2)
                emb = lambda w: m.ve.embeds_from_wavs([w], sample_rate=16000).mean(0); ref_e = emb(librosa.load(REF, sr=16000)[0])
            best = None
            for k in range(6):
                torch.manual_seed(11 + 100 * k)
                parts = re.split(r"(?<=[.?!]) +", t) if PAUSE or k > 2 else [t]  # short openers can get swallowed: say sentences one by one
                w = np.concatenate([np.concatenate([librosa.effects.trim(m.generate(p, cfg_weight=CFG)[0].numpy(), top_db=38)[0], np.zeros(int(m.sr * float(PAUSE or .22)), np.float32)]) for p in parts]); w = librosa.effects.trim(w, top_db=38)[0]
                w16 = librosa.resample(w, orig_sr=m.sr, target_sr=16000)
                heard = " ".join(s.text.strip() for s in asr.transcribe(w16, beam_size=5)[0]); acc = difflib.SequenceMatcher(None, norm(t), norm(heard)).ratio()
                e = emb(w16); sim = float(np.dot(ref_e, e) / np.linalg.norm(ref_e) / np.linalg.norm(e)); rate = len(t.split()) / (len(w) / m.sr)
                score = acc + .3 * sim - (.2 if not 1.5 < rate < 4 else 0)
                if best is None or score > best[0]: best = (score, w, acc, sim, rate, heard)
                if acc > .95 and sim > .8 and 1.5 < rate < 4: break
            _, w, acc, sim, rate, heard = best; w = w * (.09 / (np.sqrt(np.mean(w ** 2)) + 1e-9)); w = w / max(1, np.abs(w).max() / .97)
            sf.write(c, np.concatenate([w, np.zeros(int(m.sr * .08), w.dtype)]), m.sr, subtype="PCM_16")
            print(f"{'ok   ' if acc > .95 else 'CHECK'} acc={acc:.2f} voice={sim:.2f} words/s={rate:.1f} tries={k + 1}\n   script: {t}\n   heard:  {heard}", flush=True)
        even_out(c, out, t)


if __name__ == "__main__": main()
