# PyInstaller spec for the game service (milestone 1 foundation).
#   <service venv>\python -m PyInstaller build\service.spec --noconfirm --distpath build\dist --workpath build\work
# Output: build\dist\service\service.exe (one folder: faster start than one file).
# The venv must NOT contain torch, chromadb, sentence-transformers or misaki's
# [en] extra (phonemizer/espeak are GPL): see build\requirements-service.txt.
from PyInstaller.utils.hooks import collect_all, copy_metadata

datas, binaries, hiddenimports = [], [], []
for pkg in ("spacy", "en_core_web_sm", "misaki", "thinc", "srsly", "catalogue", "confection",
            "num2words", "onnxruntime", "tokenizers", "websockets", "blis", "cymem", "preshed",
            "murmurhash", "wasabi", "weasel"):
    d, b, h = collect_all(pkg)
    datas += d
    binaries += b
    hiddenimports += h
for pkg in ("spacy", "en_core_web_sm", "thinc", "spacy-legacy", "spacy-loggers", "catalogue"):
    try:
        datas += copy_metadata(pkg)  # spaCy finds its registered functions through entry points
    except Exception:
        pass

# The built-in themes (their JSON only): the DM's stylist borrows their bubble
# shapes for characters it gives a look of their own (poc/speaker_style.py).
datas += [("../game/themes/*.json", "themes")]
# The audio workers (phase 8) are run by the audio models' own Pythons, not
# imported: they ship as plain files next to the service.
datas += [("../poc/audio/*.py", "audio")]
# The languages the game can be played in (poc/language.py).
datas += [("../poc/lang/*.json", "lang")]

a = Analysis(
    ["../poc/service.py"],
    pathex=["../poc"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports + ["voice", "embeddings", "vector_store", "campaign", "agents",
                                   "orchestrator", "world_state", "world_graph", "wikiformats",
                                   "speaker_style", "theme_schema", "knowledge", "suggestions",
                                   "creator_remote", "create_session", "session_dev", "creator_style",
                                   "sound_plan", "audio_library", "sound_designer", "sound_mix", "pronounce", "speakers",
                                   "language", "wiki_translate", "judge", "reader",
                                   "understanding", "voice_multi", "repeats", "timeflow", "invention"],
    excludes=["torch", "tensorflow", "chromadb", "sentence_transformers", "phonemizer",
              "espeakng_loader", "tkinter", "matplotlib", "IPython", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="service", console=True)
coll = COLLECT(exe, a.binaries, a.datas, name="service")
