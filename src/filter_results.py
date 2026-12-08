import re
import pandas as pd

def filter_results(
    input_csv="merged_db.csv",
    output_csv="merged_db_filtered_clean.csv",
    audit_log_csv="prisma_automated_exclusion_log.csv",
    max_year=2026
):

    df = pd.read_csv(input_csv, low_memory=False)
    total_raw = len(df)

    py = pd.to_numeric(df["PY"], errors="coerce").fillna(max_year).astype(int)
    title = df["TI_raw"].fillna(df["TI"]).fillna("")
    abstract = df["AB_raw"].fillna(df["AB"]).fillna("")
    keywords = df["DE_raw"].fillna(df["DE"]).fillna("") + " " + df["ID"].fillna("")
    source = df["SO"].fillna("")
    doc_type = df["DT"].fillna("")
    doi = df["DI"].fillna("").astype(str).str.strip()

    full_text = (title + " " + keywords + " " + source + " " + abstract).str.lower()

    domain_filters = {
        "E1_Medical_Clinical_Bio": (
            r"\b(?:patient\w*|clinical|hospital\w*|surgery|surgical|cancer\w*|tumor\w*|oncology|"
            r"cardiac|cardiovascular|alzheimer\w*|dementia|diabetes|glucose|insulin|dental|"
            r"orthodontic\w*|pregnancy|fetal|neonatal|pet and spect|biocomputing|biomedical|"
            r"healthcare|medical|disease\w*|patholog\w*|anatom\w*|rehabilitation|wearable\w*|"
            r"eeg|ecg|emg|neurolog\w*|pharmac\w*|drug discovery|vaccine\w*|pandemic|covid-19|"
            r"sars-cov-2|epidemic\w*|orthopaedic|bone\w*)\b"
        ),
        "E2_Agriculture_Food_Ecology": (
            r"\b(?:animal\w*|livestock|poultry|cattle|pig\w*|dairy|aquaponics|hydroponics|"
            r"aquaculture|greenhouse\w*|crop\w*|agricultur\w*|agronom\w*|farming|irrigation|"
            r"soil\w*|plant growth|forestry|bakery|dough|food processing|olive oil|fermentation|"
            r"flood resilience|river flow|watershed|meteorolog\w*|oceanograph\w*|wildfire\w*|bushfire\w*)\b"
        ),
        "E3_Civil_BIM_Heritage_Education": (
            r"\b(?:cultural heritage|heritage|archaeolog\w*|museum\w*|monument\w*|"
            r"building information model\w*|bim|construction project\w*|construction management|"
            r"concrete|masonry|pavement|asphalt|bridge\w*|tunnel\w*|seismic|earthquake\w*|"
            r"geotechnic\w*|excavat\w*|wharf|wharves|architectural|urban planning|"
            r"occupant comfort|thermal comfort|indoor air quality|smart home\w*|home appliance\w*|"
            r"classroom\w*|teaching|upskilling|personnel training|welding training)\b"
        ),
        "E4_Economics_Textiles_VR_Traffic": (
            r"\b(?:oeconomia|equilibrium-quarterly|economic policy|marketing|retail\w*|e-commerce|"
            r"textile\w*|fabric\w*|garment\w*|spinning|weaving|dyeing|hologram\w*|holographic|"
            r"lunar|deep-space|virtual reality|augmented reality|mixed reality|metaverse|kinematic experience|"
            r"urban traffic|traffic flow|traffic prediction|pedestrian\w*|driver behavior|autonomous vehicle\w*|"
            r"self-driving|lane change|vehicular network\w*|v2x|v2g|uav\w*|drone\w*|"
            r"supply chain\w*|cold chain|job shop|dynamic scheduling|warehouse|logistics|"
            r"ergonomic\w*|human-centric|human-robot collaboration|operator 4\.0|worker\w*|"
            r"coal mine|mining|mineral|drilling|3d printing|additive manufacturing|laser metal deposition|"
            r"wire arc|melt pool|optical network\w*|lightpath\w*|massive mimo|cognitive radio)\b"
        ),
    }

    # Protect core benchmark studies from accidental keyword exclusion
    protected_pattern = (
        r"twin-adapt|digital twins for anomaly detection in the industrial internet of things|"
        r"real-world anomaly detection by using digital twin"
    )
    is_protected = title.str.lower().str.contains(protected_pattern, regex=True)

    reasons, keep_flags = [], []
    for i in range(total_raw):
        if py.iloc[i] > max_year:
            reasons.append(f"Excluded: Publication Year > {max_year} ({py.iloc[i]})")
            keep_flags.append(False)
        elif "retracted" in doc_type.iloc[i].lower() or "retracted" in title.iloc[i].lower():
            reasons.append("Excluded: Retracted Publication")
            keep_flags.append(False)
        elif doi.iloc[i] == "" or doi.iloc[i].lower() == "nan":
            reasons.append("Excluded: Missing Persistent DOI")
            keep_flags.append(False)
        elif not is_protected.iloc[i]:
            matched_cat = next(
                (cat for cat, pat in domain_filters.items() if re.search(pat, full_text.iloc[i])),
                None
            )
            if matched_cat:
                reasons.append(f"Excluded ({matched_cat})")
                keep_flags.append(False)
            else:
                reasons.append("Retained for Screening")
                keep_flags.append(True)
        else:
            reasons.append("Retained for Screening (Protected Core Study)")
            keep_flags.append(True)

    df_log = pd.DataFrame({
        "Record_Index": df.index + 1,
        "Year": py,
        "Title": title,
        "DOI": doi,
        "Source_DB": df["DB_Original"].fillna(df["DB"]),
        "Automated_Decision": reasons
    })
    df_log.to_csv(audit_log_csv, index=False, encoding="utf-8")

    df_clean = df[keep_flags].copy()
    df_clean.to_csv(output_csv, index=False, encoding="utf-8")

    print("=== PRISMA Automated Pre-Screening Summary (filter_results.py) ===")
    print(f"Initial merged records : {total_raw}")
    print(df_log["Automated_Decision"].value_counts().to_string())
    print(f"\nFinal retained records : {len(df_clean)} -> saved to '{output_csv}'")
    return df_clean

if __name__ == "__main__":
    filter_results()