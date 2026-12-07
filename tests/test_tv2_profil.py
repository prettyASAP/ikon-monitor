"""TV2 Csoport napi profil (2026-12): kulcsszókészlet, migráció, pontos írásmód, PDF fejezetek."""
from __future__ import annotations

import re
from pathlib import Path

from ikon.keywords import (
    ARGUS_HEADLINE_ONLY, FULL_NAME_REQUIRED, KEYWORD_CSOPORT, KEYWORD_TIER, LITERAL_REQUIRED,
    NAPI_KEYWORDS, TV2_CSOPORTOK, TV2_KEYWORDS, TV2_SZEMELYEK, TV_REQUIRED_CONTEXT,
)
from ikon.repository import KeywordRepository
from ikon.scoring import is_false_positive


class TestKeszlet:
    def test_napi_profil_a_tv2_keszlet(self):
        assert NAPI_KEYWORDS is TV2_KEYWORDS

    def test_minden_csoportszo_benne_van_egy_tierben(self):
        tierben = {kw for kws in TV2_KEYWORDS.values() for kw in kws}
        assert tierben == set(KEYWORD_CSOPORT)
        assert len(tierben) == sum(len(v) for v in TV2_CSOPORTOK.values())  # nincs duplikátum

    def test_javitott_elirasok(self):
        for jo, rossz in [("Network4", "Networ4"), ("Szabó András Csuti", "Szabó Andás Csuti"),
                          ("Dudás Gergely", "Dudás Gerely"), ("Srámek Péter", "Péter Srámek"),
                          ("Peller Anna", "elen Anna")]:
            assert jo in KEYWORD_CSOPORT and rossz not in KEYWORD_CSOPORT

    def test_ketertelmu_szavaknak_van_szurojuk(self):
        for kw in ("Prime", "Aktív", "Cool", "Mokka", "Spíler1", "Film+", "Mozi+", "RTL+"):
            assert kw in LITERAL_REQUIRED and kw in TV_REQUIRED_CONTEXT, kw
            assert KEYWORD_TIER[kw] == "tier2_kozepes"
        assert {"RTL", "ATV"} <= ARGUS_HEADLINE_ONLY

    def test_szemelyneveknel_teljes_nev_kotelezo(self):
        assert "Ördög Nóra" in TV2_SZEMELYEK and "Megasztár" not in TV2_SZEMELYEK
        assert set(TV2_SZEMELYEK) - set(LITERAL_REQUIRED) <= FULL_NAME_REQUIRED

    def test_migracio_ugyanazt_a_listat_tartalmazza(self):
        sql = (Path(__file__).parent.parent / "migrations" / "v009_tv2_profil.sql").read_text(encoding="utf-8")
        sorok = set(re.findall(r"\('((?:[^']|'')+)', '(tier\d_\w+)', 'napi'\)", sql))
        sorok = {(kw.replace("''", "'"), tier) for kw, tier in sorok}
        assert sorok == {(kw, tier) for tier, kws in TV2_KEYWORDS.items() for kw in kws}


class TestMigracio:
    def test_regi_vivantis_szavak_kikerulnek_az_uj_lista_aktiv(self, db_conn):
        # a v005/v006 régi napi szavakat a v009 törli, a seed nem hozza vissza őket
        KeywordRepository(db_conn).seed_from_python()
        aktiv = KeywordRepository(db_conn).get_active_keywords(profile="napi")
        assert "Life TV" not in aktiv and "Vaszily Miklós" not in aktiv and "Kiss Péter" not in aktiv
        assert set(aktiv) == set(KEYWORD_CSOPORT)


class TestPontosIrasmod:
    def test_film_plusz_csak_pontos_irasmoddal(self):
        assert is_false_positive("Film+", "Új film a mozikban", "", "") is True
        assert is_false_positive("Film+", "Karácsonyi sorozatmaraton a Film+ csatornán", "", "") is False

    def test_prime_kisbetus_vagy_kulfoldi_fp(self):
        assert is_false_positive("Prime", "The prime minister resigned", "", "") is True
        assert is_false_positive("Prime", "Új műsor indul a Prime csatornán", "", "") is False

    def test_aktiv_koznev_fp_musor_nem(self):
        assert is_false_positive("Aktív", "Aktív életmóddal a szív egészségéért", "", "") is True
        assert is_false_positive("Aktív", "Iszak Eszter az Aktív műsorvezetője lesz a TV2-n", "", "") is False

    def test_rtl_plusz_nem_azonos_az_rtl_lel(self):
        assert is_false_positive("RTL+", "Az RTL új évadot indít", "", "") is True
        assert is_false_positive("RTL+", "Az RTL+ streaming kínálata bővül a csatornán", "", "") is False

    def test_t_danny_mindket_irasmod(self):
        assert is_false_positive("T. Danny", "T.Danny a Megasztár zsűrijében", "", "") is False
        assert is_false_positive("T. Danny", "Danny DeVito új filmje", "", "") is True

    def test_gyakori_nev_tves_kontextus_nelkul_fp(self):
        assert is_false_positive("Molnár Viktor", "Molnár Viktor nyerte a sakkversenyt", "", "") is True
        assert is_false_positive("Molnár Viktor", "Molnár Viktor új műsort kap a TV2-n", "", "") is False


class TestPdfFejezetek:
    def test_fejezetek_a_lista_sorrendjeben(self):
        from ikon.api.pdf_report import _fejezetek
        cikkek = [
            {"score_reason": "Megasztár(T1)+40 | TV2(T2)+20", "matched_keywords": "[]"},
            {"score_reason": "TV2(T2)+20", "matched_keywords": "[]"},
            {"score_reason": "RTL(T2)+20", "matched_keywords": "[]"},
            {"score_reason": "nézettség(T3)+5", "matched_keywords": "[]"},
        ]
        fej = _fejezetek(cikkek)
        assert [f for f, _ in fej] == ["TV2 Csoport – corporate hírek", "Konkurencia",
                                       "TV2 képernyősök és műsorok", "Egyéb"]
        assert fej[2][1] == [cikkek[0]]  # a konkrétabb (T1) szó csoportja nyer

    def test_regi_profil_fejezet_nelkul(self):
        from ikon.api.pdf_report import _fejezetek
        cikkek = [{"score_reason": "Life TV(T2)+20", "matched_keywords": "[]"}]
        assert _fejezetek(cikkek) == [(None, cikkek)]


class TestEllenorLeletek:
    """A független ellenőr leletei (2026-12-07)."""

    def test_ragozott_nev_nem_fp(self):
        assert is_false_positive("Ördög Nóra", "Ördög Nórát kirúgták a TV2-től", "", "") is False
        assert is_false_positive("Peller Anna", "Peller Annával beszélgettünk a műsorról", "", "") is False
        assert is_false_positive("Ördög Nóra", "Ördög Péter és Kis Nóra esküvője", "", "") is True

    def test_kontextus_szohatarral(self):
        assert is_false_positive("Kincsvadászok", "Kincsvadászok a régészetben", "", "") is True
        assert is_false_positive("Molnár Viktor", "Molnár Viktor nyerte a sakkversenyt", "", "eladásra kínált díjátadás nézőpont") is True
        assert is_false_positive("Mokka", "Mokka kávé receptje vendégeknek", "", "") is True
        assert is_false_positive("Aktív", "Aktív pihenés a Balatonnál", "", "Aktív kikapcsolódás. A kiadás szerint") is True

    def test_dr_matyas_szokoz_nelkul(self):
        assert is_false_positive("Dr. Mátyás", "Dr.Mátyás a Sztárban Sztár színpadán", "", "") is False

    def test_pdf_fejezet_csak_tv2_napi_futasnal(self):
        from ikon.api.pdf_report import _fejezetek
        cikkek = [{"score_reason": "TV2(T2)+20", "matched_keywords": "[]"}]
        assert _fejezetek(cikkek, {"keyword_profile": "iko", "started_at": "2026-12-08T10:00:00"}) == [(None, cikkek)]
        assert _fejezetek(cikkek, {"keyword_profile": "napi", "started_at": "2026-11-30T10:00:00"}) == [(None, cikkek)]
        assert _fejezetek(cikkek, {"keyword_profile": "napi", "started_at": "2026-12-07T10:00:00"})[0][0] == "TV2 Csoport – corporate hírek"


class TestUgyfelnev:
    """Látható ügyfélnév: TV2 Csoport a felületen és a PDF-ben (2026-12-07)."""

    def test_pdf_cim_tv2_csak_tv2_futasnal(self):
        from ikon.api.pdf_report import _pdf_cim
        assert _pdf_cim({"keyword_profile": "napi", "started_at": "2026-12-07T10:00:00"}) == "TV2 Csoport · Sajtófigyelés"
        assert _pdf_cim({"keyword_profile": "iko", "started_at": "2026-12-08T10:00:00"}) == "Sajtófigyelés"
        assert _pdf_cim({"keyword_profile": "napi", "started_at": "2026-11-30T10:00:00"}) == "Sajtófigyelés"

    def test_felulet_es_fajlnev_tv2(self):
        gyoker = Path(__file__).parent.parent
        for rel, kell, tilos in [
            ("frontend/index.html", "<title>TV2 Csoport · sajtófigyelés</title>", "IKON Monitor"),
            ("frontend/src/Riport.jsx", "<b>TV2 Csoport</b> · sajtófigyelés", "IKON Monitor"),
            ("frontend/src/App.jsx", 'className="ph-title">TV2 Csoport<', "IKON Monitor"),
            ("frontend/src/Riport.jsx", "TV2-Sajtofigyeles-", "Sajtoelemzes"),
            ("ikon/api/routers/runs.py", "TV2-Sajtofigyeles-", "Sajtoelemzes"),
        ]:
            szoveg = (gyoker / rel).read_text(encoding="utf-8")
            assert kell in szoveg and tilos not in szoveg, rel
