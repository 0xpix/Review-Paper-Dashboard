from typing import List, Dict, Optional, Tuple, Any
import pandas as pd
import json
import os
import re
import time
from datetime import datetime
from functools import lru_cache
try:
    import requests  # optional; only used if available
except Exception:  # pragma: no cover
    requests = None  # type: ignore

# Order common names (supports multiple spellings used in data/assets)
ORDER_COMMON_NAME = {
    # Chiroptera
    "Chiroptera": "Bats",
    # Carnivora
    "Carnivora": "Carnivores",
    # Primates
    "Primates": "Primates",
    # Rodentia
    "Rodentia": "Rodents",
    # Artiodactyla and variants present in assets
    "Artiodactyla": "Even-toed ungulates",
    "Artiodactyls": "Even-toed ungulates",
    # Proboscidea and asset variant
    "Proboscidea": "Elephants",
    "Proboscideans": "Elephants",
    # Scandentia and asset variant
    "Scandentia": "Treeshrews",
    "Treeshrew": "Treeshrews",
}

# Minimal seed mapping (used to pre-populate cache). Extend as needed.
SEED_SPECIES_COMMON_NAME: Dict[str, str] = {
    "Panthera leo": "Lion",
    "Rattus rattus": "Black rat",
    "Homo sapiens": "Human",
    "Gorilla gorilla": "Western gorilla",
    "Pongo pygmaeus": "Bornean orangutan",
    "Pteropus vampyrus": "Large flying fox",
    # User-specified cervids and suids
    "Cervus elaphus": "Red deer",
    "Cervus nippon": "Sika deer",
    "Sus scrofa domestica": "Domestic pig",
    # Helpful extras
    "Sus scrofa": "Wild boar",
    # Primates seeds
    "Indri indri": "Indri",
    "Varecia variegata": "Black-and-white ruffed lemur",
    "Hylobates albibarbis": "Bornean white-bearded gibbon",
    "Hylobates muelleri": "Müller's gibbon",
    "Nomascus hainanus": "Hainan gibbon",
    "Hylobates funereus": "Bornean grey gibbon",
    # Bats example
    "Rousettus aegyptiacus": "Egyptian fruit bat",
}

# Ecological role mapping with species-level overrides and order defaults
SPECIES_ECOLOGICAL_ROLE: Dict[str, str] = {
    "Panthera leo": "Top predator",
    "Rattus rattus": "Seed predator",
    "Pteropus vampyrus": "Pollinator, Seed disperser",
}

ORDER_ECOLOGICAL_ROLE_DEFAULT: Dict[str, str] = {
    "Chiroptera": "Pollinator, Seed disperser",
    "Rodentia": "Seed predator",
    "Carnivora": "Top predator",
    "Primates": "Seed disperser",
    "Artiodactyla": "Herbivore",
    "Artiodactyls": "Herbivore",
    "Proboscidea": "Mega-herbivore",
    "Proboscideans": "Mega-herbivore",
    "Scandentia": "Insectivore",
    "Treeshrew": "Insectivore",
}

# IUCN status mapping for a handful of species (fallback to unknown)
SPECIES_IUCN_STATUS: Dict[str, str] = {
    "Panthera leo": "Vulnerable",
    "Rattus rattus": "Least Concern",
    "Gorilla gorilla": "Critically Endangered",
    "Pongo pygmaeus": "Critically Endangered",
}

"""Known or indicative human pathogens mapping.
Strings are short and conventional; prefer species-level, otherwise order-level.
"""
SPECIES_PATHOGENS: Dict[str, str] = {
    "Rattus rattus": "Hantaviruses; Leptospira spp.",
    "Sus scrofa domestica": "Hepatitis E virus (HEV-3, 4); Influenza A (swine)",
}

ORDER_PATHOGENS_DEFAULT: Dict[str, str] = {
    "Chiroptera": "Rabies lyssavirus; SARS-related coronaviruses (some species)",
    "Rodentia": "Hantaviruses; Leptospira spp.",
    "Carnivora": "Rabies lyssavirus (some species)",
    "Artiodactyla": "Brucella spp. (some taxa)",
    "Artiodactyls": "Brucella spp. (some taxa)",
    "Primates": "Simian retroviruses (occupational, some taxa)",
    "Proboscidea": "—",
}

# Color mapping for conservation status (used by DataTable style conditions)
STATUS_COLOR = {
    "Least Concern": "#16a34a",      # green-600
    "Near Threatened": "#65a30d",    # lime-600
    "Vulnerable": "#d97706",         # amber-600
    "Endangered": "#ea580c",         # orange-600
    "Critically Endangered": "#b91c1c", # red-700
    "Data Deficient": "#6b7280",     # gray-500
    "Not Evaluated": "#6b7280",
    "—": "#6b7280",
}


# --------- Enrichment cache & lookup ----------
ENABLE_SPECIES_ENRICHMENT_ONLINE = str(os.getenv("ENABLE_SPECIES_ENRICHMENT_ONLINE", "0")).lower() in {"1", "true", "yes"}
DATA_CACHE_PATH = os.path.join("data", "taxa_enrichment_cache.json")


def _load_cache() -> Dict[str, Dict[str, str]]:
    try:
        if os.path.exists(DATA_CACHE_PATH):
            with open(DATA_CACHE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    # { species: { common_name, common_name_source, pathogens, pathogens_source, enrichment_confidence, enrichment_notes, last_updated } }
                    return {str(k): {str(kk): str(vv) for kk, vv in v.items()} for k, v in data.items()}
    except Exception:
        pass
    return {}


def _save_cache(cache: Dict[str, Dict[str, str]]) -> None:
    try:
        os.makedirs(os.path.dirname(DATA_CACHE_PATH), exist_ok=True)
        with open(DATA_CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except Exception:
        # Fail silently; lookup will still return a value
        pass


def _rate_sleep():
    # Gentle rate limit between external calls
    time.sleep(0.25)


def _gbif_common_name(sci: str) -> Optional[str]:
    if not ENABLE_SPECIES_ENRICHMENT_ONLINE or not requests:
        return None
    try:
        _rate_sleep()
        r = requests.get(
            "https://api.gbif.org/v1/species/match",
            params={"name": sci}, timeout=6
        )
        if r.status_code != 200:
            return None
        m = r.json() or {}
        # Accept only species rank and accepted usage
        if m.get("rank", "").lower() not in {"species", "subspecies"}:
            return None
        usage_key = m.get("usageKey") or m.get("speciesKey")
        if not usage_key:
            return None
        _rate_sleep()
        r2 = requests.get(f"https://api.gbif.org/v1/species/{usage_key}", timeout=6)
        if r2.status_code != 200:
            return None
        j = r2.json() or {}
        vn = j.get("vernacularName")
        if vn and isinstance(vn, str):
            return vn
        # Scan vernaculars list for English
        vs = j.get("vernacularNames") or []
        for item in vs:
            if str(item.get("language", "")).lower() in ("en", "eng", "english"):
                name = item.get("vernacularName")
                if name:
                    return name
    except Exception:
        return None
    return None


def _itis_common_name(sci: str) -> Optional[str]:
    if not ENABLE_SPECIES_ENRICHMENT_ONLINE or not requests:
        return None
    try:
        _rate_sleep()
        r = requests.get("https://www.itis.gov/ITISWebService/jsonservice/searchByScientificName", params={"srchKey": sci}, timeout=6)
        if r.status_code != 200:
            return None
        data = r.json() or {}
        results = data.get("scientificNames") or []
        if not results:
            return None
        # pick first exact species-rank match
        best = None
        for item in results:
            rank = str(item.get("rank", "")).lower()
            if rank == "species" and item.get("combinedName", "").lower() == sci.lower():
                best = item
                break
        best = best or results[0]
        tsn = best.get("tsn")
        if not tsn:
            return None
        _rate_sleep()
        r2 = requests.get("https://www.itis.gov/ITISWebService/jsonservice/getCommonNamesFromTSN", params={"tsn": tsn}, timeout=6)
        if r2.status_code != 200:
            return None
        j = r2.json() or {}
        names = j.get("commonNames") or []
        # Prefer English
        for item in names:
            if str(item.get("language", "")).lower().startswith("eng"):
                return item.get("commonName")
        if names:
            return names[0].get("commonName")
    except Exception:
        return None
    return None


def _wikidata_common_name(sci: str) -> Optional[str]:
    if not ENABLE_SPECIES_ENRICHMENT_ONLINE or not requests:
        return None
    try:
        _rate_sleep()
        # Use WBK search API (via Wikidata search); simple heuristic
        r = requests.get("https://www.wikidata.org/w/api.php", params={
            "action": "wbsearchentities",
            "search": sci,
            "language": "en",
            "format": "json",
            "type": "item",
        }, timeout=8)
        if r.status_code != 200:
            return None
        j = r.json() or {}
        for res in j.get("search", []):
            label = res.get("label")
            desc = str(res.get("description", "")).lower()
            if label and ("species" in desc or "animal" in desc or "mammal" in desc):
                return label
    except Exception:
        return None
    return None


def _iucn_common_name(_: str) -> Optional[str]:
    # Typically requires API token; skipping by default
    return None


def _normalize_scientific_name(s: str) -> Tuple[str, Optional[str]]:
    """Return (primary_name, species_fallback) removing authorship and handling subspecies.
    e.g., 'Sus scrofa domestica' -> ('Sus scrofa domestica', 'Sus scrofa')
    """
    if not isinstance(s, str):
        return "", None
    s1 = re.sub(r"\s+", " ", s.strip())
    s1 = re.sub(r"\s+[A-Za-z\-\.]+$", lambda m: m.group(0) if len(s1.split()) <= 2 else m.group(0), s1)
    parts = s1.split()
    if len(parts) >= 3:
        return s1, f"{parts[0]} {parts[1]}"
    if len(parts) == 2:
        return s1, None
    return s1, None


def _confidence_score(exact_species: bool, has_en_vernacular: bool, cross_agree: bool, genus_only: bool) -> float:
    score = 0.0
    if exact_species:
        score += 0.6
    if has_en_vernacular:
        score += 0.2
    if cross_agree:
        score += 0.2
    if genus_only:
        score -= 0.4
    return max(0.0, min(1.0, score))


@lru_cache(maxsize=2048)
def lookup_common_name(scientific_name: Optional[str]) -> str:
    res = enrich_common_name(scientific_name)
    return res.get("common_name", "—")


@lru_cache(maxsize=2048)
def enrich_common_name(scientific_name: Optional[str]) -> Dict[str, Any]:
    """Return enrichment dict with common name provenance and confidence.
    Keys: common_name, common_name_source, enrichment_confidence, enrichment_notes
    """
    empty = {
        "common_name": "—",
        "common_name_source": "fallback",
        "enrichment_confidence": 0.0,
        "enrichment_notes": "",
    }
    if not isinstance(scientific_name, str) or not scientific_name.strip():
        return empty
    sci_raw = scientific_name.strip()
    # Quick skip for ambiguous entries
    amb = sci_raw.lower()
    if any(t in amb for t in ["multiple", "sp.", "cf.", "unknown", "genus"]):
        return empty
    sci, fallback = _normalize_scientific_name(sci_raw)
    cache = _load_cache()
    if sci in cache:
        row = cache[sci]
        # Do not overwrite manual
        if row.get("common_name_source") == "manual" and row.get("common_name"):
            return {
                "common_name": row.get("common_name", "—"),
                "common_name_source": row.get("common_name_source", "cache"),
                "enrichment_confidence": float(row.get("enrichment_confidence", 0) or 0),
                "enrichment_notes": row.get("enrichment_notes", ""),
            }
        # Use cached if present
        if row.get("common_name"):
            return {
                "common_name": row.get("common_name", "—"),
                "common_name_source": row.get("common_name_source", "cache"),
                "enrichment_confidence": float(row.get("enrichment_confidence", 0) or 0),
                "enrichment_notes": row.get("enrichment_notes", ""),
            }
    # Seed mapping first
    if sci in SEED_SPECIES_COMMON_NAME:
        common = SEED_SPECIES_COMMON_NAME[sci]
        conf = 0.8
        cache[sci] = {
            **cache.get(sci, {}),
            "common_name": common,
            "common_name_source": "manual",
            "enrichment_confidence": str(conf),
            "enrichment_notes": "seed mapping",
            "last_updated": datetime.utcnow().isoformat() + "Z",
        }
        _save_cache(cache)
        return {"common_name": common, "common_name_source": "manual", "enrichment_confidence": conf, "enrichment_notes": "seed mapping"}
    # External lookups (optional; disabled by default)
    results: List[Tuple[str, str]] = []  # (name, source)
    if ENABLE_SPECIES_ENRICHMENT_ONLINE:
        gbif = _gbif_common_name(sci)
        if gbif:
            results.append((gbif, "gbif"))
        elif fallback:
            gbif_fb = _gbif_common_name(fallback)
            if gbif_fb:
                results.append((gbif_fb, "gbif"))
        itis = _itis_common_name(sci)
        if itis:
            results.append((itis, "itis"))
        wd = _wikidata_common_name(sci)
        if wd:
            results.append((wd, "wikidata"))
        iucn = _iucn_common_name(sci)
        if iucn:
            results.append((iucn, "iucn"))
    chosen: Optional[Tuple[str, str]] = results[0] if results else None
    cross_agree = False
    if results and len({n.lower() for n, _ in results}) == 1:
        cross_agree = True
    # Confidence flags
    exact_species = True if not fallback or (fallback and sci.lower() != fallback.lower()) else True
    has_en_vernacular = bool(results)
    genus_only = False
    conf = _confidence_score(exact_species, has_en_vernacular, cross_agree, genus_only)
    if chosen:
        name, src = chosen
        cache[sci] = {
            **cache.get(sci, {}),
            "common_name": name,
            "common_name_source": src,
            "enrichment_confidence": str(conf),
            "enrichment_notes": "",
            "last_updated": datetime.utcnow().isoformat() + "Z",
        }
        _save_cache(cache)
        return {"common_name": name, "common_name_source": src, "enrichment_confidence": conf, "enrichment_notes": ""}
    # Fallback: store '—'
    cache[sci] = {
        **cache.get(sci, {}),
        "common_name": "—",
        "common_name_source": "fallback",
        "enrichment_confidence": "0",
        "enrichment_notes": "",
        "last_updated": datetime.utcnow().isoformat() + "Z",
    }
    _save_cache(cache)
    return empty


def combine_order(order_value: str) -> str:
    if not isinstance(order_value, str) or not order_value.strip():
        return "—"
    latin = order_value.strip()
    common = ORDER_COMMON_NAME.get(latin, ORDER_COMMON_NAME.get(latin.capitalize(), None))
    if not common and latin in ORDER_COMMON_NAME:
        common = ORDER_COMMON_NAME[latin]
    if not common:
        # Try reverse variants (assets plural/singular)
        alt = {
            "Artiodactyla": "Artiodactyls",
            "Artiodactyls": "Artiodactyla",
            "Proboscidea": "Proboscideans",
            "Proboscideans": "Proboscidea",
            "Scandentia": "Treeshrew",
            "Treeshrew": "Scandentia",
        }.get(latin)
        if alt and alt in ORDER_COMMON_NAME:
            common = ORDER_COMMON_NAME[alt]
    return f"{latin} ({common})" if common else latin


def infer_role(species: str, order_value: str) -> str:
    if species in SPECIES_ECOLOGICAL_ROLE:
        return SPECIES_ECOLOGICAL_ROLE[species]
    if order_value in ORDER_ECOLOGICAL_ROLE_DEFAULT:
        return ORDER_ECOLOGICAL_ROLE_DEFAULT[order_value]
    # Try alternates
    alt = {
        "Artiodactyla": "Artiodactyls",
        "Artiodactyls": "Artiodactyla",
        "Proboscidea": "Proboscideans",
        "Proboscideans": "Proboscidea",
        "Scandentia": "Treeshrew",
        "Treeshrew": "Scandentia",
    }.get(order_value)
    if alt and alt in ORDER_ECOLOGICAL_ROLE_DEFAULT:
        return ORDER_ECOLOGICAL_ROLE_DEFAULT[alt]
    return ""


def infer_status(species: str) -> str:
    return SPECIES_IUCN_STATUS.get(species, "—")


def infer_pathogens(species: str, order_value: str) -> str:
    if species in SPECIES_PATHOGENS:
        return SPECIES_PATHOGENS[species]
    if order_value in ORDER_PATHOGENS_DEFAULT:
        return ORDER_PATHOGENS_DEFAULT[order_value]
    # Try alternates
    alt = {
        "Artiodactyla": "Artiodactyls",
        "Artiodactyls": "Artiodactyla",
        "Proboscidea": "Proboscideans",
        "Proboscideans": "Proboscidea",
        "Scandentia": "Treeshrew",
        "Treeshrew": "Scandentia",
    }.get(order_value)
    if alt and alt in ORDER_PATHOGENS_DEFAULT:
        return ORDER_PATHOGENS_DEFAULT[alt]
    return ""


def build_species_table_rows(analytics_df: pd.DataFrame, order_value: str) -> List[Dict[str, str]]:
    """Return list of row dicts for DataTable with enriched fields for a given taxon/order.
    Expected columns in analytics_df: 'Species' (scientific name). Optional: 'Taxa Order List'.
    """
    if analytics_df is None or analytics_df.empty:
        return []
    # Unique species for this taxon
    if "Species" not in analytics_df.columns:
        return []
    species_values = sorted([s for s in analytics_df["Species"].dropna().unique()])
    rows: List[Dict[str, str]] = []
    for sci in species_values:
        # Handle unspecified species with placeholders and skip lookups
        if isinstance(sci, str) and sci.strip().lower() in {"multiple", "not specified"}:
            rows.append({
                "Scientific Name": "Not specified",
                "Common Name": "–",
                "Order (Latin + Common)": "No specific species reported",
                "Ecological Role": "",
                "Conservation Status": "—",
                "Known Human Pathogens": "—",
            })
            continue
        common_info = enrich_common_name(sci)
        common = common_info.get("common_name", "—")
        order_combined = combine_order(order_value)
        role = infer_role(sci, order_value)
        status = infer_status(sci)
        pathogens = infer_pathogens(sci, order_value) or "—"
        rows.append({
            "Scientific Name": sci,
            "Common Name": common or "—",
            "Order (Latin + Common)": order_combined,
            "Ecological Role": role,
            "Conservation Status": status,
            "Known Human Pathogens": pathogens,
        })
    return rows


def enrich_taxa_dataframe(df: pd.DataFrame, order_value: str) -> pd.DataFrame:
    """Add enrichment columns to a taxa dataframe (non-destructive).
    Adds: common_name, common_name_source, pathogens, pathogens_source, enrichment_confidence, enrichment_notes
    Does not overwrite existing, non-empty Common Name values (considers them manual).
    """
    if df is None or df.empty or "Species" not in df.columns:
        return df
    df = df.copy()
    # Initialize columns
    for col in [
        "common_name", "common_name_source", "pathogens", "pathogens_source", "enrichment_confidence", "enrichment_notes"
    ]:
        if col not in df.columns:
            df[col] = None
    # If a 'Common Name' column exists and is non-empty, respect it
    has_manual = "Common Name" in df.columns
    def _enrich_row(row):
        sci = row.get("Species")
        # Determine order from explicit column if present, else provided
        ord_val = row.get("Taxa Order List") or order_value
        # Common name
        if has_manual and isinstance(row.get("Common Name"), str) and row.get("Common Name").strip() and row.get("Common Name").strip() != "—":
            common_name = row.get("Common Name").strip()
            common_source = "manual"
            conf = 0.9
            notes = "manual value in dataset"
        else:
            ci = enrich_common_name(sci)
            common_name = ci.get("common_name", "—")
            common_source = ci.get("common_name_source", "fallback")
            conf = ci.get("enrichment_confidence", 0.0)
            notes = ci.get("enrichment_notes", "")
        # Pathogens
        path = infer_pathogens(sci, ord_val) or "—"
        path_src = "review" if sci in SPECIES_PATHOGENS else ("review" if ord_val in ORDER_PATHOGENS_DEFAULT else "none")
        return pd.Series({
            "common_name": common_name,
            "common_name_source": common_source,
            "pathogens": path,
            "pathogens_source": path_src,
            "enrichment_confidence": float(conf) if isinstance(conf, (int, float, str)) else 0.0,
            "enrichment_notes": notes,
        })
    enrich_cols = df.apply(_enrich_row, axis=1)
    for c in enrich_cols.columns:
        df[c] = enrich_cols[c]
    # Persist to cache per species
    cache = _load_cache()
    for sci, sub in df.groupby("Species"):
        if not isinstance(sci, str) or not sci.strip():
            continue
        sci = sci.strip()
        entry = cache.get(sci, {})
        # Never overwrite manual entries
        if entry.get("common_name_source") == "manual" and entry.get("common_name"):
            pass
        else:
            # Pick first non-null row for consistency
            row0 = sub.iloc[0]
            entry.update({
                "common_name": str(row0.get("common_name") or "—"),
                "common_name_source": str(row0.get("common_name_source") or "fallback"),
                "pathogens": str(row0.get("pathogens") or "—"),
                "pathogens_source": str(row0.get("pathogens_source") or "none"),
                "enrichment_confidence": str(row0.get("enrichment_confidence") or "0"),
                "enrichment_notes": str(row0.get("enrichment_notes") or ""),
                "last_updated": datetime.utcnow().isoformat() + "Z",
            })
            cache[sci] = entry
    _save_cache(cache)
    return df


# Seed cache at import with curated mapping (append-only)
def _seed_cache_with_curated():
    cache = _load_cache()
    changed = False
    for sci, name in SEED_SPECIES_COMMON_NAME.items():
        if sci not in cache or not cache[sci].get("common_name"):
            cache[sci] = {
                **cache.get(sci, {}),
                "common_name": name,
                "common_name_source": "manual",
                "enrichment_confidence": "0.8",
                "enrichment_notes": "seed mapping",
                "last_updated": datetime.utcnow().isoformat() + "Z",
            }
            changed = True
    if changed:
        _save_cache(cache)


_seed_cache_with_curated()
