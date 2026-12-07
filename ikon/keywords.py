"""
Kulcsszó definíciók és forrástípus listák.

A kulcsszavak 3 tierre vannak osztva a várható zajszint alapján.
Új kulcsszó hozzáadásához az alábbi listákat bővítsd – a pipeline
automatikusan felveszi.
"""
from __future__ import annotations

KEYWORDS: dict[str, list[str]] = {
    "tier1_specifikus": [
        # Cégnevek – pontos egyezésnél 40 pont
        "IKO Műsorgyártó Magyarország Kft.",
        "IKO Műsorgyártó",
        "IKO Magyarország",
        "IKO Production",
        "IKO Productions",
        "Dialogue Creatives Kft.",
        "Dialogue Creatives",
        "Dialogue Creative Agency",
        "Dialogue reklámügynökség",
        "Indamedia Sales House",
        # Személyek
        "Somodi Hajnalka",
        "Vaszily Miklós",
        # Események
        "Big Picture Conference",
        "Televíziós Újságírók Díja",
        "Magyar Mozgókép Díj",
        "Mozgókép Fesztivál",
    ],
    "tier2_kozepes": [
        # Rövidítések / közepes zajszintű tulajdonnevek – 20 pont (FP nélkül)
        "IKO",
        "Dialogue",
        "Indamedia",
        "TV2",
        "Kovács Gergely",
        "Big Picture",
        "Nielsen közönségmérés",
        # Iparági specifikus kifejezések
        "televíziós műsorgyártás",
        "televíziós produkció",
        "műsorgyártás",
        "filmgyártás",
        "magyar filmgyártás",
        "produkciós cég",
        "executive producer",
    ],
    "tier3_generikus": [
        # Általános iparági kifejezések – 5 pont
        "producer",
        "nézettség",
        "nézettségi adatok",
        "médiapiac",
        "televíziós piac",
        "magyar televíziózás",
        "televíziós reklámpiac",
        "csatornaindítás",
        "csatorna-megújulás",
        "műsorstruktúra",
        "közönségmérés",
        "televíziós közönségarány",
        "content marketing",
        "branded content",
        "natív hirdetés",
        "natív tartalom",
        "szponzorált tartalom",
        "tartalomstratégia",
        "gyártó cég",
    ],
}

# ---------------------------------------------------------------------------
# TV, Rádió, Műsorok profil kulcsszavai
# ---------------------------------------------------------------------------

TV_RADIO_KEYWORDS: dict[str, list[str]] = {
    "tier1_specifikus": [
        # Egyedi műsorcímek – minimális FP-kockázat
        "Megasztár",
        "Sztárban Sztár",
        "Sztárban Sztár All Stars",
        "A Nagy Duett",
        "Séfek Séfe",
        "Petőfi TV",
        "Petőfi Rádió",
        "Szerencsekerék",
        "Hal a tortán",
        "Nagy Ő",
        "Zsákbamacska",
        "Legyen Ön is Milliomos",
        "Házasság első látásra",
        "1% Klub",
        "Magyarország Szeretlek",
        "Petőfi Zenei Díj",
        "Vigyázat gyerekkel vagyok",
        "A szemfényvesztő",
        "Vészhelyzet az állatkórházban",
        "Next Topmodell Hungary",
        "Mutasd a hangod",
        "Gáspárék",
        "Szuperpáros",
        "Pénzt vagy éveket",
        "Neked énekelek",
        "Nicsak, kivagyok",
        "Ázsia Express",           # eredeti: "Ázsia Express 1-2 évad" → annotáció eltávolítva
        "50 milliós játszma",
        "Mintaapák",
        "Ninja Warrior",
        "Áll az alku",
        "Bezár a bazár",
    ],
    "tier2_kozepes": [
        # Ismert műsorcímek, de rövid / angolul / köznévként is élhetnek
        "Kincsvadászok",
        "True Crimes",
        "Farm VIP",
        "A Dal",
        # Magyar médiacsoportok – tulajdonosváltás, leépítés, szerkesztőségi hírek
        "Mediaworks",
    ],
    "tier3_generikus": [
        # Egyszavas köznevek – magas FP-kockázat, de monitorizálandók
        # Farm: mezőgazdasági cikkek is egyeznek (~85-95% FP)
        # Piramis: pénzügyi piramisjáték, Egyiptom (~80% FP)
        # Pepe: Schobert Bálint beceneve, de egyben brand/mém (~60% FP)
        # Totem, Kísértés: köznév/kulturális szó (~70-75% FP)
        "Kísértés",
        "Farm",
        "Piramis",
        "Pepe",
        "Totem",
    ],
}

# ---------------------------------------------------------------------------
# TV T3 show-context szűrők  (DS2: required-context FP detekció)
# Ha a cikk NEM tartalmaz ilyen mintát → a T3 egyezés hamis pozitív.
# TV műsorhírek elsősorban bulvárlapokban jelennek meg (DS2: ne büntesse a scoring).
# ---------------------------------------------------------------------------

# Tévés kontextus a TV2 profil szavaihoz. Szóhatárral: az „adás” a „kiadás”-ban, a „néző” a
# „nézőpont”-ban is benne van, szóhatár nélkül a minta szinte minden cikkre illeszkedne.
_TV_CTX = r"\b(tv2|televízi|csatorn(?!áz)|műsor|képernyő|stúdió|sorozat|premier|nézettség)"
# Csatorna- és műsornevekhez a film, adás és vetítés is kontextus
_CSAT_CTX = r"\b(tv2|televízi|csatorn(?!áz)|műsor|képernyő|stúdió|sorozat|premier|nézettség|film|adás(?!vétel)|vetít)"

TV_REQUIRED_CONTEXT: dict[str, str] = {
    # T3 kulcsszavak – show-kontextus hiánya → FP
    "Farm":     r"(műsor|adás|epizód|évad|versenyző|kiesett|szavazás|reality|RTL|TV2|döntő|farm\s+vip|farmos)",
    "Piramis":  r"(műsor|adás|epizód|évad|versenyző|kiesett|szavazás|reality|RTL|TV2|döntő|nyeremény|játékos)",
    "Kísértés": r"(műsor|adás|epizód|évad|versenyző|szavazás|reality|RTL|TV2|viasat|pár|couple)",
    "Pepe":     r"(schobert|gáspár|reality|műsor|RTL|TV2|adás|celeb|sztár|bálint)",
    "Totem":    r"(műsor|adás|epizód|évad|versenyző|kiesett|szavazás|reality|RTL|TV2|törzs|döntő)",
    # T2 magas FP-kockázatú kulcsszavak
    "A Dal":    r"(eurovízi|eurovision|dalverseny|döntő|finálé|győztes|versenyez|felvonul)",
    "True Crimes": r"(rtl|tv2|műsor|adás|epizód|évad|bűnügyi\s+műsor)",
    # T1 grammatikailag kétértelmű show-cím – DS + keywording QA lelet
    # "Nagy Ő" az irodalmi/köznapi "nagy ő" fordulatoktól megkülönböztetendő
    "Nagy Ő":   r"(reality|műsor|RTL|TV2|versenyző|randizik|döntő|flört|bachelor|szavaz|évad|kiesett)",
    # ---------------------------------------------------------------------------
    # HTÉN profil – film-kontextus hiánya → FP (whitelist logika)
    # ---------------------------------------------------------------------------
    # T3: Demjén Ferenc önálló zenészi karrierje ~90-95% FP; csak film-ctx esetén nem FP
    "Demjén Ferenc":   r"(htén|hogyan\s+tudnék\s+élni|film|mozi|musical|kirády|zenés\s+film|premier|moziadaptáci)",
    # T2: ismert sztárok – HTÉN-kontextus nélkül nem releváns a film-monitornak
    "Marics Peti":     r"(htén|hogyan\s+tudnék|film|mozi|kirády|zenés|musical|premier|\bbemutató\b)",
    "Orosz Dénes":     r"(htén|hogyan\s+tudnék|film|mozi|kirády|demjén|musical|premier|\bbemutató\b)",
    "Dyga Zsombor":    r"(htén|hogyan\s+tudnék|film|mozi|kirády|demjén|musical|premier|\bbemutató\b)",
    # T1: "ember" = közszó + "Márk" = gyakori keresztnév → politikai cikkekben is előfordul
    "Ember Márk":      r"(htén|hogyan\s+tudnék|film|mozi|kirády|demjén|musical|premier|\bbemutató\b)",
    # T2: köznyelvi fordulat is ("mindig ugyanúgy csinálja") – whitelist kötelező
    "Mindig ugyanúgy": r"(htén|hogyan\s+tudnék|film|mozi|kirády|musical|premier|\bbemutató\b|zenés)",
    # ---------------------------------------------------------------------------
    # NAPI profil – TV2 Csoport: kétértelmű szavak és gyakori nevek (tévés kontextus nélkül FP)
    # ---------------------------------------------------------------------------
    "Prime":        _CSAT_CTX,
    "Aktív":        r"\b(tv2|műsor|magazin|iszak|czippán|gelencsér|műsorvezet|adás|stúdió)",
    "Cool":         _CSAT_CTX,
    "Mokka":        r"\b(tv2|műsor|reggeli|műsorvezet|adás|stúdió)",
    "Spíler1":      r"\b(tv2|csatorn(?!áz)|sport|közvetít|meccs|műsor)",
    "Spíler2":      r"\b(tv2|csatorn(?!áz)|sport|közvetít|meccs|műsor)",
    "Mozi+":        _CSAT_CTX,
    "Film+":        _CSAT_CTX,
    "RTL+":         _CSAT_CTX,
    "reklámadó":    r"\b(reklám|médi|televízi|csatorn(?!áz)|tv2|rtl)",
    "Újratervezés": _CSAT_CTX,
    "Kincsvadászok": _CSAT_CTX,
    "Kert Attila":  r"\b(network4|közmédia|mtva|médi|televízi|csatorn(?!áz)|műsor|vezérigazgató)",
    "Dudás Gergely": r"\b(rtl|médi|televízi|csatorn(?!áz)|műsor|igazgató|vezérigazgató)",
    "Farkas Fanni":  _TV_CTX,
    "Ambrus István": _TV_CTX,
    "Molnár Viktor": _TV_CTX,
    "Papp Szabi":    _TV_CTX,
    "Reisz András":  _TV_CTX,
    "Herceg Erika":  r"\b(tv2|műsor|megasztár|zsűri|énekes|sztárban|televízi|adás)",
    "Dr. Mátyás":    r"\b(tv2|sztárban|sztár|gála|műsor|énekes|televízi)",
}

# DS2: bulvár büntetés kizárva TV show T3 kulcsszavaknál
# (ezekre a bulvársajtó az elsődleges forrás, a penalty kontraproduktív)
TV_T3_SHOW_KEYWORDS: frozenset[str] = frozenset(TV_RADIO_KEYWORDS.get("tier3_generikus", []))

# ---------------------------------------------------------------------------
# HTÉN – „Hogyan tudnék élni nélküled?" profil kulcsszavai
# ---------------------------------------------------------------------------

HTEN_KEYWORDS: dict[str, list[str]] = {
    "tier1_specifikus": [
        # Film teljes cím-variációk – minimális FP-kockázat
        "Hogyan tudnék élni nélküled",
        "Hogyan tudnék élni nélküled?",
        "HTÉN",
        "Hogyan tudnék élni nélküled film",
        "Hogyan tudnék élni nélküled mozi",
        "Hogyan tudnék élni nélküled 2",
        "Hogyan tudnék élni nélküled folytatás",
        "HTÉN 2",
        # IKO-direkt kapcsolat – T1-es cikk mindig releváns
        "Kirády Attila IKO",
        # Filmspecifikus compound kifejezések
        "Demjén musical film",
        "Mindig ugyanúgy film",
        # Kevéssé ismert színészek – alacsony önálló FP-kockázat
        "Kormos Anett",
        "Goda Krisztina",
        "Törőcsik Franciska",
        "Ember Márk",
        "Márkus Luca",
        "Varga-Járó Sára",
        "Brasch Bence",
    ],
    "tier2_kozepes": [
        # Rendező/producer – közepes FP (IKO-s, de önálló cikkei is vannak)
        "Kirády Attila",
        "Kirády Attila producer",
        # Ismert sztárok – TV_REQUIRED_CONTEXT szűri a nem-HTÉN cikkeket
        "Marics Peti",
        "Orosz Dénes",
        "Dyga Zsombor",
        # Demjén-örökség kifejezések – közepes FP, monitoring értékes
        "Demjén-slágerek",
        "Demjén film",
        # Sláger-cím – nagyon magas köznyelvi FP → required context kötelező
        "Mindig ugyanúgy",
    ],
    "tier3_generikus": [
        # Legendás zenész – ~90% FP, csak film-kontextussal nem FP
        "Demjén Ferenc",
    ],
}

# DS2: bulvár büntetés kizárva HTÉN film T3 kulcsszavaknál is
# (filmpremier-hírek elsősorban szórakoztató/bulvár médiában jelennek meg)
HTEN_T3_FILM_KEYWORDS: frozenset[str] = frozenset(HTEN_KEYWORDS.get("tier3_generikus", []))

# ---------------------------------------------------------------------------
# NAPI profil – TV2 Csoport (2026-12-07-től; előtte Media Vivantis: Life TV + Ozone TV)
# A négy csoport a megrendelő listájának fejezetei; a PDF-ben is fejezet lesz belőlük.
# ---------------------------------------------------------------------------

TV2_CSOPORTOK: dict[str, list[str]] = {
    "TV2 Csoport – corporate hírek": [
        "TV2", "TV2 Csoport", "TV2Play", "Planet TV", "reklámadó",
    ],
    "TV2 kábelcsatornák": [
        "SuperTV2", "FEM3", "Mozi+", "TV2 Comedy", "Prime", "Zenebutik", "Moziverzium",
        "Spíler1", "Spíler2", "Izaura TV", "TV2 Séf", "TV2 Kids", "JockyTV",
    ],
    "Konkurencia": [
        "RTL", "RTL+", "Film+", "Cool", "Vidus Gabriella", "Kolosi Péter", "Dudás Gergely",
        "Borsány-Gyenes András", "Network4", "ATV", "Kert Attila",
    ],
    "TV2 képernyősök és műsorok": [
        "Ördög Nóra", "Till Attila", "Stohl András", "Liptai Claudia", "Lékai-Kiss Ramóna",
        "Palik László", "Gelencsér Tímea", "Szedmák Zita", "Farkas Fanni", "Pachmann Péter",
        "Fenyvesi Zoltán", "Ambrus István", "Czippán Anett", "Iszak Eszter", "Barta Sylvia",
        "Brockhauser Barbara", "Reisz András", "Váczi Gergely", "Istenes László", "Holdampf Linda",
        "Henry Kettner", "Szabó András Csuti", "Lissák Laura", "Herceg Erika", "Marics Péter",
        "T. Danny", "Dallos Bogi", "Krausz Gábor", "Vomberg Frigyes", "Tischler Petra",
        "Demcsák Zsuzsa", "Papp Szabi", "Molnár Viktor", "Katona Szandra", "Peller Anna",
        "Nagyházi Lőrinc", "Megyesi Balázs", "Fertőszögi Péter", "Kasza Tibi", "Goják Jana",
        "Mokka", "Mokkacino", "TV2 Híradó", "Aktív", "Kincsvadászok", "Kincsvadászok VIP", "Újratervezés",
        "Megasztár", "Shodeinde Dorka", "Rubay Laci", "Helfy Roxy", "Glazzard Olivér",
        "Sztárban Sztár", "Sztárban Sztár Gála", "Dér Heni", "Gubik Petra", "Nótár Mary",
        "Veréb Tamás", "Srámek Péter", "Dr. Mátyás",
    ],
}

# Kulcsszó → csoport (fejezet) gyors lookup
KEYWORD_CSOPORT: dict[str, str] = {kw: cs for cs, kws in TV2_CSOPORTOK.items() for kw in kws}

# Nem személynevek a készletben; minden más személy, akinél a teljes névalak kötelező
_TV2_NEM_SZEMELY: frozenset[str] = frozenset({
    *TV2_CSOPORTOK["TV2 Csoport – corporate hírek"], *TV2_CSOPORTOK["TV2 kábelcsatornák"],
    "RTL", "RTL+", "Film+", "Cool", "Network4", "ATV",
    "Mokka", "Mokkacino", "TV2 Híradó", "Aktív", "Kincsvadászok", "Kincsvadászok VIP", "Újratervezés",
    "Megasztár", "Sztárban Sztár", "Sztárban Sztár Gála",
})
TV2_SZEMELYEK: list[str] = [kw for kw in KEYWORD_CSOPORT if kw not in _TV2_NEM_SZEMELY]

# T2: rövid vagy köznévként is élő szavak, és gyakori személynevek – kontextus kell (TV_REQUIRED_CONTEXT).
# Minden más T1: egyedi márka-, műsor- és személynév, önmagában azonosít.
_TV2_T2: list[str] = [
    "TV2", "reklámadó",
    "Mozi+", "Prime", "Spíler1", "Spíler2",
    "RTL", "RTL+", "Film+", "Cool", "ATV", "Kert Attila",
    "Mokka", "Aktív", "Újratervezés", "Kincsvadászok",
    "Farkas Fanni", "Ambrus István", "Molnár Viktor", "Papp Szabi", "Reisz András",
    "Herceg Erika", "Dudás Gergely", "Dr. Mátyás",
]

TV2_KEYWORDS: dict[str, list[str]] = {
    "tier1_specifikus": [kw for kw in KEYWORD_CSOPORT if kw not in _TV2_T2],
    "tier2_kozepes": list(_TV2_T2),
    "tier3_generikus": [],
}

# A napi profil kulcsszavai (a DB 'napi' profilja ebből seedelődik, a v009 migráció erre cseréli)
NAPI_KEYWORDS: dict[str, list[str]] = TV2_KEYWORDS

# Az Argus ezeknél csak a címben keres: a szövegtörzsben a puszta említés („az RTL-nek nyilatkozott”)
# nem a csatornáról szól, és a napi találatszám (ATV ~230, RTL ~50) elárasztaná a riportot.
ARGUS_HEADLINE_ONLY: frozenset[str] = frozenset({"RTL", "ATV"})

# Ezeknél az Argus tövezés nélkül (match=exact) keres: a „+” nélkül maradó „film” tövezve napi
# ~180 cikk, hétfőn (3 napos ablak) elérné az 500-as találati plafont, tövezés nélkül ~100.
ARGUS_EXACT: frozenset[str] = frozenset({"Film+", "Mozi+", "RTL+"})

# Az Argus keresése kis-nagybetű-független és a „+” jelet eldobja (Film+ = film, RTL+ = RTL),
# ezért ezeknél a cikk szövegében a pontos írásmódnak is meg kell lennie (kis-nagybetű érzékeny).
LITERAL_REQUIRED: dict[str, str] = {
    "Film+":  r"Film\+",
    "Mozi+":  r"Mozi\+",
    "RTL+":   r"RTL\+",
    "Prime":  r"\bPrime\b",
    "Aktív":  r"\bAktív",
    "Cool":   r"\bCool\b",
    "ATV":    r"\bATV\b",
    "Mokka":  r"\bMokk[aá]",
    "Spíler1": r"\bSpíler\s?1",
    "Spíler2": r"\bSpíler\s?2",
    "T. Danny": r"\bT\.\s?Danny",
    "Dr. Mátyás": r"\bDr\.\s?Mátyás",
}

# NAPI T3: nincs (a TV2 készletben minden szó T1 vagy T2).
NAPI_T3_KEYWORDS: frozenset[str] = frozenset()

# Egyesített T3 bulvár-mentességi lista (TV show + HTÉN film + NAPI)
T3_NO_BULVAR_KEYWORDS: frozenset[str] = TV_T3_SHOW_KEYWORDS | HTEN_T3_FILM_KEYWORDS | NAPI_T3_KEYWORDS

# Személy-néveknél a teljes névalaknak (egybefüggő frázisként) meg kell jelennie
# a cikk szövegében – hirkereso.hu tokenizált keresésnél a névkomponensek
# egymástól függetlenül is megjelenhetnek (pl. "Kiss Márió" + "Magyar Péter"
# → hamisan illeszkedik a "Kiss Péter" kulcsszóra).
# Kivétel: Vaszily Miklós – annyira egyedi, hogy önmagában is azonosítja a személyt.
FULL_NAME_REQUIRED: frozenset[str] = frozenset({
    # iko_ceg profil
    "Kovács Gergely",
    # NAPI profil – TV2: minden személynév (T. Danny és Dr. Mátyás írásmódját a LITERAL_REQUIRED kezeli)
    *[kw for kw in TV2_SZEMELYEK if kw not in LITERAL_REQUIRED],
    # HTÉN profil
    "Ember Márk",
    "Marics Peti",
    "Orosz Dénes",
    "Dyga Zsombor",
    "Demjén Ferenc",
})

# ---------------------------------------------------------------------------
# IKO kombinált profil (iko_ceg + tv_radio_musorok + hten egybeolvasztva)
# ---------------------------------------------------------------------------

def _merge(*dicts: dict) -> dict:
    """Három profil tier-jeit egyesíti, duplikátumok nélkül (sorrend megtartva)."""
    merged: dict[str, list[str]] = {}
    for d in dicts:
        for tier, kws in d.items():
            seen = set(merged.get(tier, []))
            merged.setdefault(tier, []).extend(kw for kw in kws if kw not in seen)
            seen.update(kws)
    return merged

IKO_COMBINED_KEYWORDS: dict[str, list[str]] = _merge(
    KEYWORDS, TV_RADIO_KEYWORDS, HTEN_KEYWORDS
)

# ---------------------------------------------------------------------------
# Gyors lookup táblák  (DS3: mind a négy profilt tartalmazza)
# ---------------------------------------------------------------------------

KEYWORD_TIER: dict[str, str] = {
    **{kw: tier for tier, kws in KEYWORDS.items() for kw in kws},
    **{kw: tier for tier, kws in TV_RADIO_KEYWORDS.items() for kw in kws},
    **{kw: tier for tier, kws in HTEN_KEYWORDS.items() for kw in kws},
    **{kw: tier for tier, kws in NAPI_KEYWORDS.items() for kw in kws},
}

ALL_KEYWORDS: list[str] = [
    kw for kws in KEYWORDS.values() for kw in kws
] + [
    kw for kws in TV_RADIO_KEYWORDS.values() for kw in kws
] + [
    kw for kws in HTEN_KEYWORDS.values() for kw in kws
] + [
    kw for kws in NAPI_KEYWORDS.values() for kw in kws
]

# ---------------------------------------------------------------------------
# Kontextus szavak (részleges egyezés a szövegben – bónusz pontokhoz)
# ---------------------------------------------------------------------------

CONTEXT_WORDS: list[str] = [
    "tv2", "műsor", "produkci", "csatorn", "televízi",
    "nézett", "médiai", "gyártó", "reklám", "adás", "sorozat",
]

# ---------------------------------------------------------------------------
# Tier 3 médiaipari-specifikus kulcsszavak
# (médiaipari forrásból jövő cikkeknél Felülvizsgálandóba kerülnek)
# ---------------------------------------------------------------------------

TIER3_MEDIA_CORE: frozenset[str] = frozenset({
    "médiapiac",
    "televíziós piac",
    "televíziós reklámpiac",
    "nézettség",
    "nézettségi adatok",
    "közönségmérés",
    "televíziós közönségarány",
    "csatornaindítás",
    "csatorna-megújulás",
    "műsorstruktúra",
    "magyar televíziózás",
})

# ---------------------------------------------------------------------------
# False positive reguláris kifejezések tier2 kulcsszavakhoz
# ---------------------------------------------------------------------------

FALSE_POSITIVE_PATTERNS: dict[str, list[str]] = {
    # IKO: minden IKO...-val kezdődő kulcsszóra a _is_false_positive() kezeli
    # (nagybetűs \bIKO\b hiánya → FP)
    "Dialogue": [
        r"dialogue(?!\s+creative)",
        r"párbeszéd",
    ],
    "producer": [
        r"\bproducer\b(?!\s*:?\s*(?:iko|dialogue|tv2|indamedia|vaszily|somodi|kovács))",
    ],
    "Big Picture": [
        r"big picture(?!\s+conference)",
    ],
    "Kovács Gergely": [
        # Politikai kontextus → FP (MKKP-vezető, nem a TV2 ügyvezetője)
        # A negatív lookahead eltávolítva: névelők (a, az) közbülső szavak miatt tévesen triggelt
        r"kutya\s*párt|mkkp|társelnök|képviselő|politikus|önkormányzat|polgármester|parlamenti|frakció",
    ],
}

# ---------------------------------------------------------------------------
# Forrástípus klasszifikáció
# (hirkereso.hu forrásnév → SourceType)
# ---------------------------------------------------------------------------

SOURCES_MEDIA: frozenset[str] = frozenset({
    # Hírportálok
    "444.hu", "24.hu", "hvg.hu", "Telex", "Index", "Index - g", "Index - kf",
    "Infostart", "Origo", "Népszava", "MagyarHang", "MHírlap", "MNemzet",
    "Mandiner", "Demokrata", "Klubrádió", "Hírklikk",
    # Gazdasági / üzleti
    "VG", "Portfólió", "Pénzc.", "Tőzsdefórum", "Mfor", "PiacProfit",
    "Economx", "Forbes", "Privátbankár", "SzMo.hu", "Kontroll.hu",
    # Médiaipar specifikus
    "Médiapiac", "Media1", "Mark&Média", "Kreatív", "Marketing&Media",
    # TV / rádió hírek
    "ATV", "Hír TV",
    # TV csatorna-portálok (show-hírek elsődleges forrásai – keywording QA lelet)
    "RTL.hu", "rtl.hu", "TV2.hu", "tv2.hu", "Tv2.hu",
    "M1", "M2", "Duna TV", "Duna World", "Petőfi TV",
    # Egyéb komoly
    "Ma.hu", "Alon.hu", "DigHungary", "ACNews", "Contextus",
})

SOURCES_TABLOID: frozenset[str] = frozenset({
    "Blikk", "Blikk.", "BorsOnline", "Femcafe", "Life.hu", "Glamour",
    "Femina",
    "Kiskegyed", "NLC", "InStyle", "Rúzs Online", "Dívány", "Elle",
    "Cosmopolitan", "Ripost", "StarFM", "Sassy", "IgényesFfi",
    "Twice", "Metropol", "Bors", "Story", "Hot!", "Sláger FM",
    # Show/celeb portálok (TV műsortartalom elsőrendű forrásai)
    "Port.hu", "Sztárlexikon", "Bestmagazin", "Poptarisznya",
    "Sztar.hu", "sztar.hu",
})
