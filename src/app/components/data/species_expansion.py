from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict, Any
import re
import pandas as pd


# --- Public contract ---------------------------------------------------------
# Inputs: main_df (from main sheet), details_df (from 'Details-On-Multiple-Species')
# Expected stable keys in priority: 'paper_id' | 'DOI/Link' | composite 'Title'+'Year'
# Output: DataFrame with new canonical columns:
#   - 'Species List': List[str]
#   - 'Species Display': str
#   - 'Species Source': Literal['original','expanded_from_Details_On_Multiple_Species','unspecified']
#   - 'species_report': diagnostic report dataframe (optional separate return)


AMBIGUOUS_TOKENS = {
    "multiple", "multiple species", "various", "several", "unspecified", "unknown", "mixed",
    "spp.", "sp.", "genus", "-", "n/a", "na", "none",
}


def _clean_token(s: str) -> str:
    if not isinstance(s, str):
        return ""
    s1 = re.sub(r"\s+", " ", s.strip())
    s1 = s1.strip(";,. ")
    return s1


def _normalize_scientific_case(s: str) -> str:
    # Normalize scientific name casing: Genus species [subspecies...]
    s = _clean_token(s)
    if not s:
        return s
    parts = s.split()
    if not parts:
        return ""
    # First token capitalized, subsequent tokens lowercase (keep hyphens/dots)
    norm: List[str] = []
    for i, p in enumerate(parts):
        if i == 0:
            norm.append(p[:1].upper() + p[1:].lower())
        else:
            norm.append(p.lower())
    return " ".join(norm)


def _extract_scientific_name(token: str) -> Optional[str]:
    """Extract a likely scientific name from a token which may include a common name,
    e.g., 'Brown rat (rattus rattus)' -> 'Rattus rattus'. Returns None if not found.
    """
    if not isinstance(token, str):
        return None
    s = token.strip()
    # Prefer parentheses content if it looks like binomial
    m = re.search(r"\(([A-Za-z][A-Za-z\-]+\s+[a-z][a-z\-]+)\)", s)
    if m:
        return _normalize_scientific_case(m.group(1))
    # Else search for a binomial anywhere with capitalized genus
    m2 = re.search(r"\b([A-Z][A-Za-z\-]+\s+[a-z][a-z\-]+)\b", s)
    if m2:
        return _normalize_scientific_case(m2.group(1))
    # Else search for a lowercase binomial inside text and normalize
    m3 = re.search(r"\b([a-z][a-z\-]+\s+[a-z][a-z\-]+)\b", s)
    if m3:
        return _normalize_scientific_case(m3.group(1))
    return None


def parse_species_field(raw: Any) -> List[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        items = raw
    else:
        s = str(raw)
        # Split by ; , \n
        parts = re.split(r"[;,\n]", s)
        items = [p for p in (part.strip() for part in parts) if p]
    out: List[str] = []
    seen = set()
    for item in items:
        low = item.strip().lower()
        if not low or low in AMBIGUOUS_TOKENS:
            continue
        picked = _extract_scientific_name(item) or item
        norm = _normalize_scientific_case(picked)
        if norm and norm not in seen:
            seen.add(norm)
            out.append(norm)
    return out


def build_stable_key(df: pd.DataFrame) -> pd.Series:
    # Priority: paper_id -> DOI/Link -> Title+Year
    if 'paper_id' in df.columns:
        key = df['paper_id'].astype(str)
    elif 'ID' in df.columns:
        key = df['ID'].astype(str)
    elif 'id' in df.columns:
        key = df['id'].astype(str)
    elif 'Paper ID' in df.columns:
        key = df['Paper ID'].astype(str)
    elif 'DOI/Link' in df.columns:
        key = df['DOI/Link'].astype(str)
    else:
        title = df.get('Title', pd.Series([None] * len(df))).astype(str).str.strip().str.lower()
        year = df.get('Year', pd.Series([None] * len(df))).astype(str).str.strip()
        key = (title.fillna('') + "|" + year.fillna(''))
    return key


@dataclass
class ExpansionReport:
    paper_id: str
    had_multiple: bool
    resolved: bool
    n_species: int
    notes: str


def expand_species(main_df: pd.DataFrame, details_df: Optional[pd.DataFrame]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Expand 'Multiple' species entries using a details sheet.

    Returns (updated_df, report_df)
    """
    df = main_df.copy()
    # Prepare keys
    df['_stable_key'] = build_stable_key(df)
    details = None
    if details_df is not None and not details_df.empty:
        details = details_df.copy()
        # Try to find species list column
        cand_cols = [
            'expanded_species', 'Expanded Species', 'species_list', 'Species List', 'Species', 'Species Names'
        ]
        species_col = next((c for c in cand_cols if c in details.columns), None)
        if not species_col:
            # No usable details: return original with normalization only
            details = None
        else:
            details['_stable_key'] = build_stable_key(details)
            details = details[["_stable_key", species_col]].rename(columns={species_col: "_expanded_species_raw"})

    # Compute per-row expansion
    report: List[ExpansionReport] = []
    species_lists: List[List[str]] = []
    species_displays: List[str] = []
    species_sources: List[str] = []

    # Column name in main for species
    main_species_col = 'Species' if 'Species' in df.columns else None

    # Merge details map for quick lookup
    details_map: Dict[str, List[str]] = {}
    if details is not None:
        for key, raw in zip(details['_stable_key'], details['_expanded_species_raw']):
            lst = parse_species_field(raw)
            if lst:
                details_map[str(key)] = lst

    for _, row in df.iterrows():
        key = row.get('_stable_key')
        original = row.get(main_species_col) if main_species_col else None
        had_multiple = False

        lst: List[str] = []
        source: str = 'unspecified'

        if isinstance(original, str) and original.strip():
            token = original.strip().lower()
            if token in AMBIGUOUS_TOKENS or token in {"not specified", "multiple"}:
                had_multiple = (token == "multiple")
                # Try expansion
                if key in details_map:
                    lst = details_map[key]
                    source = 'expanded_from_Details_On_Multiple_Species'
                else:
                    lst = []
                    source = 'unspecified'
            else:
                lst = parse_species_field(original)
                source = 'original'
        else:
            # No original species value
            if key in details_map:
                lst = details_map[key]
                source = 'expanded_from_Details_On_Multiple_Species'
            else:
                lst = []
                source = 'unspecified'

        display = "; ".join(lst) if lst else "—"
        species_lists.append(lst)
        species_displays.append(display)
        species_sources.append(source)

        report.append(ExpansionReport(
            paper_id=str(key),
            had_multiple=had_multiple,
            resolved=bool(lst),
            n_species=len(lst),
            notes="" if lst else ("details missing" if had_multiple else "no species provided"),
        ))

    df['Species List'] = species_lists
    df['Species Display'] = species_displays
    df['Species Source'] = species_sources

    # For backward compatibility, set 'Species' string column for UI-only use
    # If exactly one species -> that name; if multiple -> display string; if none -> 'Not specified'
    if main_species_col:
        df['Species'] = [
            lst[0] if isinstance(lst, list) and len(lst) == 1 else (disp if disp != "—" else "Not specified")
            for lst, disp in zip(df['Species List'], df['Species Display'])
        ]
    else:
        df['Species'] = [
            lst[0] if isinstance(lst, list) and len(lst) == 1 else (disp if disp != "—" else "Not specified")
            for lst, disp in zip(df['Species List'], df['Species Display'])
        ]

    # Build report df
    report_df = pd.DataFrame([r.__dict__ for r in report])
    return df.drop(columns=['_stable_key']), report_df


def explode_species(df: pd.DataFrame, list_col: str = 'Species List', out_col: str = 'Species') -> pd.DataFrame:
    """Return a species-exploded dataframe: one row per species entry.
    If list is empty, row is dropped.
    """
    if list_col not in df.columns:
        return df.copy()
    tmp = df.copy()
    tmp = tmp.explode(list_col)
    tmp = tmp[tmp[list_col].notna() & (tmp[list_col] != "")]
    tmp[out_col] = tmp[list_col]
    return tmp
