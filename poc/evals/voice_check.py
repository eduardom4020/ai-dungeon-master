"""Is a language's voice understandable, and fast enough? Each voice reads the
same story lines; a speech recogniser (faster-whisper, only for this test)
writes down what it hears; the word error rate says how much got through. It
can't say whether a voice is pleasant: listen to the .wav files for that.

    <a venv with faster-whisper, onnxruntime, numpy>/python evals/voice_check.py --out DIR [--lang pt]
"""
import argparse
import re
import sys
import time
import unicodedata
import wave
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

LINES = {
    "pt": ["A porta da taverna range devagar, e o vento frio entra com cheiro de chuva.",
           "Grimbold limpa o balcão com um pano velho e olha para você sem sorrir.",
           "Trabalho? Aqui ninguém paga adiantado, forasteiro.",
           "Não confie no homem de casaco preto; ele não esquece uma dívida.",
           "Lá fora, os cães começam a latir, e alguém bate três vezes na porta.",
           "Você tem até o amanhecer para decidir.",
           "Borla guarda o martelo, enxuga as mãos no avental e aponta para as caixas.",
           "São duas moedas de prata pela noite, e o café da manhã é por sua conta."],
    "en": ["The tavern door creaks open, and the cold wind brings in the smell of rain.",
           "Grimbold wipes the bar with an old cloth and looks at you without a smile.",
           "Work? Nobody pays up front here, stranger.",
           "Outside, the dogs start barking, and someone knocks three times on the door."],
    "es": ["La puerta de la taberna cruje despacio, y el viento frío entra con olor a lluvia.",
           "Afuera, los perros empiezan a ladrar, y alguien golpea tres veces la puerta."],
}


def words(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in t if not unicodedata.combining(c)))


def wer(ref, hyp):
    a, b = words(ref), words(hyp)
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1], len(a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voices", default="F1,F2,F3,F4,F5,M1,M2,M3,M4,M5")
    ap.add_argument("--whisper", default="small")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    import voice_multi
    ear = WhisperModel(a.whisper, device="cpu", compute_type="int8")
    v = voice_multi.MultiVoice(a.lang, threads=8)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.voices.split(","):
        errs = total = 0
        synth = audio = 0.0
        first, everything, misheard = [], [], []
        for line in LINES[a.lang]:
            t0, pieces = time.monotonic(), []
            for i, (_, pcm) in enumerate(v.speak(line, name)):
                if i == 0:
                    first.append(time.monotonic() - t0)
                pieces.append(pcm)
            synth += time.monotonic() - t0
            pcm = np.concatenate(pieces)
            audio += len(pcm) / 24000
            everything += [pcm, np.zeros(9600, dtype=np.int16)]
            f = pcm.astype(np.float32) / 32768
            f = np.interp(np.arange(0, len(f), 1.5), np.arange(len(f)), f).astype(np.float32)  # 16 kHz
            heard = " ".join(s.text for s in ear.transcribe(f, language=a.lang, beam_size=5)[0])
            e, n = wer(line, heard)
            errs, total = errs + e, total + n
            if e:
                misheard.append(heard.strip())
        with wave.open(str(out / f"{a.lang}-{name}.wav"), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(24000)
            w.writeframes(np.concatenate(everything).tobytes())
        print(f"{name}: word errors {errs}/{total} ({100 * errs / total:.1f}%), first clause {np.median(first):.2f}s, "
              f"{audio / synth:.1f}x real time, peak {max(abs(p).max() for p in everything)}"
              + (f"  heard: {misheard[:2]}" if misheard else ""), flush=True)


if __name__ == "__main__":
    main()
