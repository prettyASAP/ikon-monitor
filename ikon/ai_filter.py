"""AI-alapú relevancia szűrő – Haiku modellel, batch feldolgozással.

A TV2 Csoport figyeléséhez nem tartozó cikkeket szűri ki (külföldi hírek,
politikai tartalom, véletlenszerű kulcsszóegyezések).

Csak relevant+review kategóriára fut; ha ANTHROPIC_API_KEY hiányzik,
kihagyja magát. Haiku 5.5 ára $0.10/$0.50 per 1M token: futásonként centek.
"""
from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ikon.models import ScoredArticle

logger = logging.getLogger(__name__)

_SYSTEM = """\
A TV2 Csoport (magyar kereskedelmi televízió) sajtófigyelőjének szűrője vagy. \
A TV2-nek a saját cégére, csatornáira, műsoraira, képernyőseire és a konkurenciára \
vonatkozó MAGYAR hírek kellenek. Döntsd el cikkenként, hogy ide tartozik-e.

IDE TARTOZIK:
- A TV2 Csoport cég- és üzleti hírei: tulajdonos, vezetés, nézettség, reklámpiac, \
reklámadó, TV2Play, Planet TV, médiahatósági ügyek
- A TV2 csatornái: TV2, SuperTV2, FEM3, Mozi+, TV2 Comedy, Prime, Zenebutik, \
Moziverzium, Spíler1, Spíler2, Izaura TV, TV2 Séf, TV2 Kids, JockyTV
- A TV2 műsorai és szereplői: Mokka, Mokkacino, TV2 Híradó, Aktív, Kincsvadászok, \
Újratervezés, Megasztár, Sztárban Sztár és a bennük szereplő versenyzők, zsűritagok, \
műsorvezetők; a TV2 képernyőseinek minden híre, bulvárhíre is (válás, szerelmi élet, \
pletyka, botrány, pályaváltás, új műsor)
- A konkurencia: RTL, RTL+, Film+, Cool, Network4, ATV és vezetőik (Vidus Gabriella, \
Kolosi Péter, Dudás Gergely, Borsány-Gyenes András, Kert Attila) csatornás, \
üzleti, műsoros és személyi hírei
- Magyar médiapiac: nézettség, reklámpiac, csatornák, médiumok üzleti és szervezeti hírei

NEM TARTOZIK IDE:
- Külföldi tartalom és sztár (pl. Amazon Prime sorozat, külföldi sztárpár válása)
- Puszta említés: a cikk másról szól, és csak az szerepel benne, hogy valaki az \
RTL-nek vagy az ATV-nek nyilatkozott, vagy a tévében látta
- Politikai hír, kivéve ha közvetlenül egy médiumot érint (csatorna eladása, \
médiatörvény, médiahatósági döntés, közmédia vezetése)
- Köznévi egyezés: „aktív”, „prime minister”, „cool”, „mokka” kávé, „film” \
önmagában, ha nem a csatornáról vagy műsorról van szó
- Minden más téma (sport, gazdaság, tudomány, közélet), ha nincs magyar \
tévés vonatkozása

Ha a cikk magyar tévés szereplőről, műsorvezetőről, tehetségkutató versenyzőjéről \
vagy tévéből ismert magyar hírességről szól, és bizonytalan vagy, tartsd meg: \
egy kimaradt releváns hír nagyobb hiba, mint egy fölösleges. \
Sportolóra és politikusra ez nem vonatkozik, ha nincs tévés szerepük."""


def apply_ai_filter(
    articles: list["ScoredArticle"],
    batch_size: int = 25,
) -> list["ScoredArticle"]:
    """AI szűrő alkalmazása relevant+review cikkekre.

    - Feedback-jelölt cikkeket (feedback_decision != None) kihagyja a szűrőből.
    - Kizárt cikkek noise kategóriába kerülnek (nem törlődnek), score_reason-be
      '[ai:kizárva]' kerül – utólag ellenőrizhetők.
    - Ha ANTHROPIC_API_KEY hiányzik, az összes cikket változatlanul adja vissza.
    - Ha egy batch hibába fut, azt a batch-t megtartja (fail-safe).
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        logger.info("AI szűrő: ANTHROPIC_API_KEY hiányzik → kihagyva")
        return articles

    try:
        import anthropic as _anthropic
        client = _anthropic.Anthropic(api_key=api_key)
    except ImportError:
        logger.warning("AI szűrő: anthropic csomag nincs telepítve → kihagyva")
        return articles

    from ikon.models import Category as _Cat

    # Feedback-jelölt cikkeket nem adjuk AI-nak: a felhasználó döntése felülírja a modellét.
    passthrough = [a for a in articles if a.feedback_decision is not None]
    candidates = [a for a in articles if a.feedback_decision is None]

    result: list[ScoredArticle] = list(passthrough)
    removed = 0

    for i in range(0, len(candidates), batch_size):
        batch = candidates[i : i + batch_size]
        keep_flags = _classify_batch(batch, client)
        for article, keep in zip(batch, keep_flags):
            if keep:
                result.append(article)
            else:
                removed += 1
                logger.debug("AI kizárta: [%s] %s", article.source, article.title[:70])
                # Noise-ba teszi, nem dobja el — a statisztika és az audit megmarad.
                result.append(article.model_copy(update={
                    "category": _Cat.NOISE,
                    "score_reason": article.score_reason + " [ai:kizárva]",
                }))

    logger.info(
        "AI szűrő: %d cikk (%d feedback-védett), %d kizárva noise-ba",
        len(articles), len(passthrough), removed,
    )
    return result


def _classify_batch(articles: list["ScoredArticle"], client) -> list[bool]:
    """Visszaad egy bool listát: True = megtartandó."""
    lines: list[str] = []
    for idx, a in enumerate(articles, 1):
        excerpt = (a.excerpt or "")[:300].replace("\n", " ").strip()
        lines.append(f"{idx}. [{a.source}] {a.title}")
        if excerpt:
            lines.append(f"   {excerpt}")

    prompt = (
        "\n".join(lines)
        + "\n\nMely cikkek tartoznak a TV2 Csoport sajtófigyelésébe? "
        "Válaszolj CSAK vesszővel elválasztott sorszámokkal (pl. 1,3,7). "
        "Ha egyik sem releváns: -"
    )

    try:
        resp = client.messages.create(
            model="claude-haiku-5-5",
            # A Haiku 5.5 alapból gondolkodik, a gondolkodás is a max_tokens-be számít.
            max_tokens=4000,
            system=_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        if resp.stop_reason in ("refusal", "max_tokens"):
            logger.warning("AI batch: stop_reason=%s — batch megtartva", resp.stop_reason)
            return [True] * len(articles)
        text = "".join(b.text for b in resp.content if b.type == "text").strip()
        logger.info("AI batch tokenek: be %d, ki %d", resp.usage.input_tokens, resp.usage.output_tokens)
    except Exception as exc:
        logger.warning("AI batch hiba ('%s'…): %s — batch megtartva", articles[0].title[:30], exc)
        return [True] * len(articles)

    if text.strip() == "-":
        return [False] * len(articles)

    import re as _re
    if not _re.fullmatch(r"[\d,.\s]+", text):
        # Nem a kért formátum → fail-safe: minden cikk megmarad
        logger.warning("AI szűrő: értelmezhetetlen válasz ('%s…') — batch megtartva", text[:60])
        return [True] * len(articles)
    numbers = _re.findall(r"\d+", text)

    keep_indices: set[int] = set()
    for n in numbers:
        idx = int(n) - 1
        if 0 <= idx < len(articles):
            keep_indices.add(idx)

    return [i in keep_indices for i in range(len(articles))]
