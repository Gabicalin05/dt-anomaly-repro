import argparse
import re
from pathlib import Path
import pandas as pd

CORE_DB_MAP = {
    "REC_0012": ("S3", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0029": ("S2", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0030": ("S3", "ML Detector / Classifier", "Physics / Sim / Replay (Offline)"),
    "REC_0043": ("S2", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0044": ("S2", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0108": ("S2", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0115": ("S2", "ML Detector / Classifier", "Physics / Sim / Replay (Offline)"),
    "REC_0175": ("S2", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0273": ("S2", "ML Detector / Classifier", "Learned (Offline)"),
    "REC_0331": ("S3", "ML Detector / Classifier", "Monitoring / Load / IDS (Online)"),
    "REC_0482": ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    "REC_0561": ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    "REC_1059": ("S2", "Secondary Study / Survey", "Review / Survey"),
    "REC_1264": ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    "REC_1266": ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    "REC_1298": ("S3", "Live Twin Pipeline", "Rule / Sim / HIL (Online)"),
    "REC_1327": ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    "REC_1338": ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    "REC_1403": ("S3", "ML Detector / Classifier", "Monitoring / Load / IDS (Online)"),
    "REC_1448": ("S2", "Secondary Study / Survey", "Review / Survey"),
}

# The 6 foundational studies identified via other methods (targeted additions)
OTHER_METHODS_6 = [
    ("OTHER_01", "10.1016/j.softx.2021.100661", 2021, "WLDT: A general purpose library to build IoT digital twins", "Core (Other Methods)", "S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)"),
    ("OTHER_02", "10.48550/arXiv.2502.08262", 2025, "GenIAS: Generator for Instantiating Anomalies in Time Series", "Core (Other Methods)", "S2", "Generator / Benchmark", "Learned (Offline)"),
    ("OTHER_03", "10.14778/3632093.3632097", 2023, "TSGBench: Time Series Generation Benchmark", "Core (Other Methods)", "S2", "Generator / Benchmark", "Learned (Offline)"),
    ("OTHER_04", "10.5555/3454287.3454781", 2019, "Time-series Generative Adversarial Networks (TimeGAN)", "Core (Other Methods)", "S2", "Generator / Benchmark", "Learned (Offline)"),
    ("OTHER_05", "10.1109/TKDE.2021.3112126", 2023, "Current Time Series Anomaly Detection Benchmarks are Flawed", "Core (Other Methods)", "S3", "Generator / Benchmark", "Physics / Sim / Replay (Offline)"),
    ("OTHER_06", "10.1016/j.infsof.2022.107145", 2023, "Digital-Twin-Based Testing for Cyber-Physical Systems: A Systematic Literature Review", "Core (Other Methods)", "S3", "Secondary Study / Survey", "Review / Survey"),
]

def classify_eligible_title(title: str, doc_type: str):
    t = str(title).lower()
    dt = str(doc_type).lower()

    if "review" in dt or re.search(r"\b(survey|review|systematic knowledge mapping|taxonomy, challenges|foundations of)\b", t):
        return ("Secondary", "Secondary Study / Survey", "Review / Survey")

    has_learned = bool(re.search(
        r"\b(gan|vae|diffusion|generative|autoencoder|cyclegan|wgan|timegan|genias)\b", t
    ))
    has_instream_injection = bool(re.search(
        r"in-stream|live.*inject|online.*inject|real-time.*inject|mqtt|ditto|wldt|broker", t
    ))
    if has_learned and has_instream_injection:
        if re.search(r"pipeline|ingestion|broker|mqtt|ditto|wldt|state", t):
            return ("S1", "Ingestion / State Layer", "Learned (Online In-Stream)")
        return ("S3", "Live Twin Pipeline", "Learned (Online In-Stream)")

    if re.search(r"hardware-in-the-loop|semi-physical simulation", t):
        if re.search(r"generative adversarial|gan\b", t):
            return ("S2", "Live Twin Pipeline", "Learned (Offline)")
        return ("S3", "Live Twin Pipeline", "Rule / Sim / HIL (Online)")

    if re.search(
        r"time discrepancy|synchronization|orchestration|high-availability framework|"
        r"real-time data-processing framework|iso 23247|p4r asset description|nis2-aligned|"
        r"lightweight blockchain logging|cloud-edge mlops|proactive scheduling|"
        r"reputation ledger|ran-edge|iot architecture|digital twins at the edge", t
    ):
        return ("S1", "Ingestion / State Layer", "Monitoring / Load / IDS (Online)")

    if re.search(
        r"\b(gan|stylegan|wasserstein|ddpm|diffusion|autoencoder|generative|"
        r"adversarial|data augmentation|synthetic.*data|virtual measurement generation|"
        r"foundation models)\b", t
    ):
        if re.search(r"attack-related network flow|generating and validating synthetic failure|foundation models", t):
            return ("S2", "Generator / Benchmark", "Learned (Offline)")
        return ("S2", "ML Detector / Classifier", "Learned (Offline)")

    if re.search(
        r"real-time|edge|intrusion|cyber attack|cyber.?physical security|"
        r"false data injection|living-off-the-land|continual learning|adaptive.*learning", t
    ):
        return ("S3", "ML Detector / Classifier", "Monitoring / Load / IDS (Online)")

    return ("S3", "ML Detector / Classifier", "Physics / Sim / Replay (Offline)")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", default="../data/sr_log_1460.xlsx")
    parser.add_argument("--out", default="../outputs/tables/eligible_111_taxonomy.csv")
    args = parser.parse_args()

    sc = pd.read_excel(args.workbook, sheet_name="Screening")
    elig = sc[sc["Final_Status"].astype(str).str.startswith("Included")].copy()

    rows = []
    for _, r in elig.iterrows():
        rid = r["Record_ID"]
        if rid in CORE_DB_MAP:
            strand, out, mech = CORE_DB_MAP[rid]
            layer = "Core (DB)"
        else:
            strand, out, mech = classify_eligible_title(r["Title"], r["Document_Type"])
            layer = "Eligible (DB)"
        rows.append({
            "Record_ID": rid,
            "DOI": r["DOI"],
            "Year": int(r["Year"]),
            "Title": r["Title"],
            "Layer": layer,
            "Strand": strand,
            "OUT": out,
            "Mechanism_Mode": mech,
        })

    for s in OTHER_METHODS_6:
        rows.append(dict(zip(["Record_ID", "DOI", "Year", "Title", "Layer", "Strand", "OUT", "Mechanism_Mode"], s)))

    df_map = pd.DataFrame(rows)
    assert len(df_map) == 111, f"Expected 111 eligible studies, got {len(df_map)}"
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    df_map.to_csv(args.out, index=False, encoding="utf-8")

    prim = df_map[df_map["OUT"] != "Secondary Study / Survey"]
    out_order = [
        "ML Detector / Classifier",
        "Ingestion / State Layer",
        "Generator / Benchmark",
        "Live Twin Pipeline",
    ]
    mech_order = [
        "Learned (Offline)",
        "Physics / Sim / Replay (Offline)",
        "Monitoring / Load / IDS (Online)",
        "Rule / Sim / HIL (Online)",
        "Learned (Online In-Stream)",
    ]
    ct = pd.crosstab(prim["OUT"], prim["Mechanism_Mode"]).reindex(index=out_order, columns=mech_order, fill_value=0)
    print(f"Saved {len(df_map)} coded studies to {args.out}")
    print(f"Primary studies: {len(prim)} | Secondary/Surveys: {len(df_map) - len(prim)}\n")
    print(ct.to_string())

if __name__ == "__main__":
    main()