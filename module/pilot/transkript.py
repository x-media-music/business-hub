#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
transkript.py — Sprachnachrichten aus dem Pilot in Text verwandeln.

WO LAEUFT DAS: in der Cowork-Cloud-Umgebung (dort gibt es ffmpeg und Netz fuer
das Modell), NICHT auf Dirks Mac. Ablauf fuer Claude:

  1) auf dem Mac:   python3 scripts/pilot.py anhaenge --neu --laden
                    -> Dateien landen in module/pilot/anhaenge/
  2) die Audiodateien in die Cloud-Umgebung hochladen (device_stage_files)
  3) dort:          pip install faster-whisper --break-system-packages
                    python3 transkript.py <datei> [<datei> ...]
  4) auf dem Mac:   python3 scripts/pilot.py verlauf <aufgabe-id> --text "<Transkript>"
                    (und die Aufgabe entsprechend anlegen/aktualisieren)

Modell: "base" reicht fuer diktierte Notizen (~7 s Ladezeit, dann schnell).
Bei undeutlicher Aufnahme oder Fachbegriffen: MODELL = "small" setzen.
"""
import sys

MODELL = "base"


def main(dateien):
    from faster_whisper import WhisperModel
    m = WhisperModel(MODELL, device="cpu", compute_type="int8")
    for d in dateien:
        seg, info = m.transcribe(d, language="de", vad_filter=True)
        text = " ".join(s.text.strip() for s in seg).strip()
        print("=== %s (%.0f s) ===" % (d, getattr(info, "duration", 0)))
        print(text or "(nichts erkannt — Aufnahme zu leise oder leer)")
        print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Aufruf: python3 transkript.py <audiodatei> [...]")
    main(sys.argv[1:])
