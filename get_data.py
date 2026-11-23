"""Download OpenSLR-52 (Sinhala) and FLEURS si_lk straight into persistent storage.

Run this in Colab or Kaggle, not on your laptop, so the data lands next to the GPU.

  Colab:   from google.colab import drive; drive.mount('/content/drive')
           !python get_data.py --out /content/drive/MyDrive/sinhala-asr/data
  Kaggle:  !python get_data.py --out /kaggle/working/data   (then "Save Version" -> make it a Kaggle Dataset)

Two runs:
  1. No --zips/--speakers: grabs the 16 MB utt_spk_text.tsv (+ licence) and FLEURS si_lk.
     Use the TSV to choose dev/test speakers; save their UserIDs, one per line, in speakers.txt.
  2. --speakers speakers.txt --skip-fleurs: downloads only the audio zips those speakers need
     (each zip is ~0.9 GB; all 16 are ~15 GB).
"""
import argparse
import hashlib
import subprocess
from pathlib import Path

# Download mirrors listed on https://www.openslr.org/52/ (tried in this order)
MIRRORS = [
    "https://openslr.trmal.net/resources/52",
    "https://openslr.elda.org/resources/52",
    "https://openslr.magicdatatech.com/resources/52",
]
META_FILES = ["utt_spk_text.tsv", "LICENSE", "about.html"]

README = """# Data sources

| Dataset | Licence | Cite |
|---|---|---|
| OpenSLR-52 Large Sinhala ASR training data | CC BY-SA 4.0 | Kjartansson, O. et al. (2018) Crowd-Sourced Speech Corpora for Javanese, Sundanese, Sinhala, Nepali, and Bangladeshi Bengali. SLTU 2018, pp. 52-55. doi:10.21437/SLTU.2018-11 |
| FLEURS (si_lk) | CC BY 4.0 | Conneau, A. et al. (2022) FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech. arXiv:2205.12446 |

## BibTeX (from https://www.openslr.org/52/)

```
@inproceedings{kjartansson-etal-sltu2018,
  title = {{Crowd-Sourced Speech Corpora for Javanese, Sundanese, Sinhala, Nepali, and Bangladeshi Bengali}},
  author = {Oddur Kjartansson and Supheakmungkol Sarin and Knot Pipatsrisawat and Martin Jansche and Linne Ha},
  booktitle = {Proc. The 6th Intl. Workshop on Spoken Language Technologies for Under-Resourced Languages (SLTU)},
  year = {2018},
  address = {Gurugram, India},
  month = aug,
  pages = {52--55},
  URL = {http://dx.doi.org/10.21437/SLTU.2018-11}
}
```

OpenSLR notes the set "has been manually quality checked, but there might still be errors" -
worth a sentence in the data section of the report.

SHA-256 checksums of every downloaded file are listed in checksums.txt.
Note: CC BY-SA means anything you redistribute that is derived from OpenSLR-52
(e.g. a released dev/test transcript file) must carry the same licence.
"""


def fetch(name: str, dest: Path) -> Path:
    target = dest / name
    for base in MIRRORS:
        # -c resumes a partial download if the session dropped
        if subprocess.run(["wget", "-c", "-q", "--show-progress", "-O", str(target), f"{base}/{name}"]).returncode == 0:
            return target
    raise RuntimeError(f"Could not download {name} from any mirror")


def needed_zips(tsv: Path, speakers_file: Path) -> list[str]:
    """Which asr_sinhala_<x>.zip files hold the chosen speakers' audio.

    Assumes zips are split by the first hex character of FileID (0-9, a-f), which matches
    the 16 zip names. Check this once by unzipping one zip and looking at its FileIDs.
    """
    wanted = set(speakers_file.read_text().split())
    zips = set()
    for line in tsv.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[1] in wanted:
            zips.add(parts[0][0].lower())
    return sorted(zips)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="persistent folder (Drive or Kaggle working dir)")
    ap.add_argument("--zips", default="", help="audio zips to fetch, e.g. '0,1' -> asr_sinhala_0.zip, asr_sinhala_1.zip")
    ap.add_argument("--speakers", help="text file of chosen dev+test UserIDs; downloads only the zips they need")
    ap.add_argument("--skip-fleurs", action="store_true")
    args = ap.parse_args()

    out = Path(args.out)
    slr = out / "openslr52"
    slr.mkdir(parents=True, exist_ok=True)

    files = [fetch(n, slr) for n in META_FILES]
    zips = [s.strip() for s in args.zips.split(",") if s.strip()]
    if args.speakers:
        zips = sorted(set(zips) | set(needed_zips(slr / "utt_spk_text.tsv", Path(args.speakers))))
        print("Zips needed for these speakers:", zips)
    for z in zips:
        zf = fetch(f"asr_sinhala_{z}.zip", slr)
        subprocess.run(["unzip", "-q", "-n", str(zf), "-d", str(slr)], check=True)
        files.append(zf)

    if not args.skip_fleurs:
        from datasets import load_dataset  # pip install datasets soundfile librosa

        fl = load_dataset("google/fleurs", "si_lk")
        fl.save_to_disk(str(out / "fleurs_si_lk"))
        print({split: len(ds) for split, ds in fl.items()})

    with open(out / "checksums.txt", "a") as f:
        for p in files:
            f.write(f"{sha256(p)}  {p.relative_to(out)}\n")
    (out / "DATA_README.md").write_text(README)
    print("Done ->", out)


if __name__ == "__main__":
    main()
