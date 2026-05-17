from typing import Optional
from pydantic import BaseModel, Field


class Composer(BaseModel):
    name: str = Field(description="Composer's full name in original-language form, e.g. 'Edvard Grieg'.")
    lifespan: Optional[str] = Field(default=None, description="Birth–death years, e.g. '1843–1907'. Empty if unknown.")


class Track(BaseModel):
    number: int = Field(description="Track number on the disc, 1-indexed.")
    title: str = Field(
        description=(
            "Track title in ORIGINAL LANGUAGE (Norwegian/Danish/German/dialect — never translated). "
            "Preserve autograph spelling (e.g. 'Min Tanke er et mægtigt Fjeld', 'Tytebæret')."
        )
    )
    work: Optional[str] = Field(
        default=None,
        description="Parent work / opus context, e.g. 'Hjertets Melodier, Op. 5' or 'Haugtussa, Op. 67'.",
    )
    movement_marking: Optional[str] = Field(
        default=None,
        description="Tempo/movement marking in original notation, e.g. 'Allegro con fuoco'. Italics-context.",
    )
    duration: Optional[str] = Field(default=None, description="MM:SS, e.g. '3:42'.")
    poet: Optional[str] = Field(default=None, description="Poet / lyricist attribution if shown, e.g. 'Aasmund Olavsson Vinje'.")
    artists: list[str] = Field(default_factory=list, description="Artists performing on this track (names only).")
    isrc: Optional[str] = Field(default=None, description="ISRC for this track if present.")


class Artist(BaseModel):
    name: str = Field(description="Artist's full name.")
    instrument: str = Field(description="Instrument / voice, e.g. 'piano', 'baritone', 'soprano'.")
    bio: Optional[str] = Field(
        default=None,
        description="English biography text as it appears in the booklet. None if no bio present.",
    )


class Credits(BaseModel):
    recording_producer: Optional[str] = None
    recording_engineer: Optional[str] = None
    mastering: Optional[str] = None
    liner_notes_author: Optional[str] = None
    english_translation: Optional[str] = None
    german_translation: Optional[str] = None
    cover_photo: Optional[str] = None
    cover_design: Optional[str] = None
    artist_photos: Optional[str] = None
    sponsor: Optional[str] = None
    cooperation: Optional[str] = None
    isrc_prefix: Optional[str] = Field(default=None, description="ISRC prefix like 'NOEHX2655' if all tracks share one.")
    ean: Optional[str] = Field(default=None, description="EAN/UPC barcode.")
    release_date: Optional[str] = Field(default=None, description="Original release date if shown.")
    p_line: Optional[str] = Field(default=None, description="℗ line as printed, e.g. '℗ 1995 Victoria'.")
    c_line: Optional[str] = Field(default=None, description="© line as printed.")
    previous_catalog: Optional[str] = Field(default=None, description="Earlier catalog number, e.g. 'VCD 19039'.")


class Booklet(BaseModel):
    catalog: Optional[str] = Field(
        default=None,
        description="LAWO catalog number in 'LWC####' form if detectable from the booklet, else None.",
    )
    album_title: str = Field(description="The album title as printed (original language).")
    composers: list[Composer] = Field(default_factory=list, description="All composers represented on the disc.")
    artists: list[Artist] = Field(default_factory=list, description="All performing artists with instrument and bio.")
    tracks: list[Track] = Field(default_factory=list, description="Complete track list in disc order.")
    total_time: Optional[str] = Field(default=None, description="Total time as printed, e.g. '76:05'.")
    liner_notes_en: Optional[str] = Field(
        default=None,
        description=(
            "English liner notes essay verbatim from the booklet. Markdown allowed for paragraph breaks. "
            "If the booklet is multilingual, use only the English version."
        ),
    )
    credits: Credits = Field(default_factory=Credits)
    notes_for_editor: list[str] = Field(
        default_factory=list,
        description=(
            "Verification flags / open issues / discrepancies you noticed (typos, missing data, "
            "rights status questions, contradictions between Excel and back-cover). Norwegian OK."
        ),
    )
    market_angles: list[str] = Field(
        default_factory=list,
        description=(
            "3–6 concrete marketing angles (repertoire rarity, anniversaries, world premieres, "
            "crossover opportunities, personal stories) for the INTERNT section. Norwegian OK."
        ),
    )
