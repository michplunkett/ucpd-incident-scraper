import logging
import re
from functools import cache

import nltk
from textblob import Word

from incident_scraper.utils.constants import INCIDENT_TYPE_INFO
from incident_scraper.utils.functions import custom_title_case
from incident_scraper.utils.incident_types import (
    map_incident_type,
    merge_split_types,
    normalize_separators,
)
from incident_scraper.utils.retry import retry


def _download_wordnet() -> None:
    # nltk reports a failed download by returning False instead of raising.
    if not nltk.download("wordnet"):
        raise RuntimeError("nltk could not download the WordNet corpus.")


@cache
def ensure_wordnet() -> None:
    """Download the WordNet corpus, unless it is already installed."""
    try:
        # The trailing slash lets nltk also look inside wordnet.zip.
        nltk.data.find("corpora/wordnet/")
    except LookupError:
        retry(
            _download_wordnet,
            retry_on=RuntimeError,
            description="The WordNet download",
        )


class Lemmatizer:
    @staticmethod
    def process(incident: str) -> str:
        ensure_wordnet()
        incident = (
            incident.replace("\\", "/")
            .replace(" (", " / ")
            .replace("(", "")
            .replace(")", "")
            .replace("&", "and")
            .replace("Inforation", INCIDENT_TYPE_INFO)
            .replace("Well Being", "Well-Being")
            .replace("Infformation", INCIDENT_TYPE_INFO)
            .replace("Hit & Run", "Hit and Run")
            .replace("Att.", "Attempted")
            .replace("Agg.", "Aggravated")
            .replace("\n", " ")
            .replace(" - ", " / ")
            .replace("/", " / ")
            .replace("`", "")
        ).strip()
        incident = custom_title_case(incident)

        incident = (
            incident.replace("Dui", "DUI")
            .replace("Uc", "UC")
            .replace("Uuw", "Unlawful Use of a Weapon")
            .replace("Non Criminal", "Non-Criminal")
        )

        incident = merge_split_types(
            normalize_separators(re.sub(r"\s{2,}", " ", incident))
        )

        i_types = []
        updated = False
        for i_type in incident.split(" / "):
            lemma = custom_title_case(
                " ".join(
                    [Word(w.lower()).lemmatize() for w in i_type.split(" ")]
                )
            )
            lemma = (
                lemma.replace("Uc", "UC")
                .replace("UCpd", "UCPD")
                .replace("Duo", "DUI")
                .replace("Dui", "DUI")
                .replace("Mean", "Means")
                .replace("Attempt ", "Attempted ")
            )

            lemma = map_incident_type(lemma)

            if i_type != lemma:
                updated = True
                i_types.append(lemma)
            else:
                i_types.append(i_type)

        if updated:
            lemma_incident = " / ".join(i_types)
            logging.info(
                f"Incident type changed from {incident} to {lemma_incident}."
            )
            return lemma_incident
        else:
            return incident
