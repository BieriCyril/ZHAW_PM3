import glob
import numpy as np


def eval_csv_emodul(filepath):
    data = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("Time"):
                continue
            parts = line.split(";")
            if len(parts) >= 5:
                data.append([float(parts[3]), float(parts[4])])  # Stress (MPa), Strain (%)

    arr = np.array(data)
    stress = arr[:, 0]
    strain = arr[:, 1]

    peak_idx = int(np.argmax(stress))
    s = strain[:peak_idx + 1]
    sig = stress[:peak_idx + 1]

    mask = (s >= 0.05) & (s <= 0.25)
    if np.sum(mask) >= 2:
        e_mpa = np.polyfit(s[mask], sig[mask], 1)[0] * 100.0
        methode = f"Lineare Regression ({int(np.sum(mask))} Punkte)"
    else:
        order = np.argsort(s)
        sig_005 = np.interp(0.05, s[order], sig[order])
        sig_025 = np.interp(0.25, s[order], sig[order])
        e_mpa = ((sig_025 - sig_005) / (0.25 - 0.05)) * 100.0
        methode = "Interpolierte Sekante (0.05 % - 0.25 %)"

    print("=" * 55)
    print(f"Datei:                     {filepath}")
    print(f"E-Modul (0.05% - 0.25%):   {e_mpa:.2f} MPa")
    print(f"Auswertemethode:           {methode}")
    print("=" * 55)


if __name__ == "__main__":
    csv_files = sorted(glob.glob("*.csv"))
    if not csv_files:
        print("Keine CSV-Dateien im aktuellen Ordner gefunden.")
    for file in csv_files:
        eval_csv_emodul(file)