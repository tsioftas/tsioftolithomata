import os
import re
import json
import functools
import hashlib
import unicodedata
import random
import html as html_lib
import jinja2
import shutil
import subprocess
import urllib.request
import urllib.parse
import urllib.error
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import TypedDict, List, Optional, Dict, Tuple, NamedTuple
from datetime import datetime
import logging
import click

import frontmatter
from .sitemap_generator import BASE_URL, is_language_variant
from .build_journal import main as build_journal
from . import (
    SITE_ROOT,
    GLOBAL_DICT,
    LANGUAGES,
    LANGUAGE_CODES,
    DEFAULT_LANG,
    PARTIAL_LANGS,
    chrome_context,
    doc_file,
    doc_url,
    lang_dir,
    lang_variants,
    combine_meta_keywords,
    count_label,
    greek_numeral,
    ui_string,
)
from ..check_page_links import main as check_page_links_main
from .sitemap_generator import main as sitemap_generator_main
from .feed_generator import FeedItem, key_add_dates, page_url, site_url, write_feeds

LOGGER = logging.getLogger(__name__)

# Maps a language code (see jsondata/languages.json) to its translation.
# A list is used for multi-line translations (i.e. descriptions); single-line
# fields (e.g. a name) use a plain str. Keys are not fixed so that adding a
# language is a data change, not a code change.
TranslationDict = Dict[str, List[str]]


class ImageDict(TypedDict):
    filename: str
    caption: TranslationDict
    # Which of the sample's lowest_taxa this photograph actually shows. A rock can
    # hold several fossils and the photographs of it vary in what they catch: of five
    # shots of a slab with an ammonite and a bivalve, some show both and some only one.
    # Absent means the photograph stands for the whole specimen, which is right for an
    # overview shot and is what every unannotated sample falls back to. The entries are
    # the sections a specimen is filed under, so a taxon key, or "unclassified" for the
    # fossil on the rock that has not been identified.
    shows: Optional[List[str]]


class TaxonDict(TypedDict):
    name: TranslationDict
    rank: str
    description: TranslationDict
    extinct: Optional[bool]
    subtaxa: Optional[Dict[str, "TaxonDict"]]


class SampleDict(TypedDict):
    lowest_taxa: str
    locality: str
    images_dir: str
    images: List[ImageDict]

@dataclass
class Sample:
    sample_id: str
    lowest_taxa: str | List[str] # There can be multiple fossils in a sample. None for unidentified samples.
    locality: str | None  # Locality can be None if not specified
    images_dir: Path
    images: List[ImageDict]
    batch_images_dir: Optional[Path] = None  # Set for items that belong to a batch
    batch_images: List[ImageDict] = field(default_factory=list)  # Overview images from the batch
    acquisition: Optional[str] = None  # e.g. "purchased" for commercially-acquired specimens
    acquisition_details: Optional[Dict[str, str]] = None  # localized provenance note for purchased specimens
    # Darwin Core identification history, oldest first; the last is the current one.
    identifications: Optional[List[Dict]] = None
    # A modern shell, not a fossil: shown apart, undated, left out of the counts.
    modern: bool = False

    @property
    def preview_images(self) -> List[dict]:
        """Images for the preview card: only this (sub-)sample's own photos.

        Batch-overview shots are excluded so they don't repeat across every
        sub-sample of a batch; they still appear in the lightbox via
        display_images.
        """
        return [{**img, 'images_dir': str(self.images_dir)} for img in self.images]

    @property
    def display_images(self) -> List[dict]:
        """All images for the lightbox, each with a per-image 'images_dir'.

        This sample's own photos come first, followed by any shared batch-overview
        shots as trailing context.
        """
        result = [{**img, 'images_dir': str(self.images_dir)} for img in self.images]
        for img in self.batch_images:
            result.append({**img, 'images_dir': str(self.batch_images_dir)})
        return result

    def to_dict(self):
        d = asdict(self)
        d["images_dir"] = str(self.images_dir)
        if self.batch_images_dir is not None:
            d["batch_images_dir"] = str(self.batch_images_dir)
        return d

    @property
    def section_keys(self) -> List[str]:
        """The sections this sample is filed under, as group_by_taxon names them."""
        taxa = self.lowest_taxa if isinstance(self.lowest_taxa, list) else [self.lowest_taxa]
        return [taxon or "unclassified" for taxon in taxa]

    def taxa_under(self, taxon: str) -> List[str]:
        """The sections of this sample that the section for `taxon` stands for.

        A taxon page can be an ancestor of what the specimen was identified as — a slab
        of bivalves is on the animalia page too — so the section stands for every one of
        the sample's taxa at or below it. A locality page's sections are the sample's own
        taxa, so there it comes back as the one.
        """
        if taxon == "unclassified":
            return [key for key in self.section_keys if key == "unclassified"]
        ancestors = get_taxon_ancestors()
        return [key for key in self.section_keys
                if key == taxon or taxon in ancestors.get(key, [])]

    @staticmethod
    def _from_dict(sample_id: str, sample_info: SampleDict) -> "Sample":
        return Sample(
            sample_id=sample_id,
            lowest_taxa=sample_info["lowest_taxa"],
            locality=sample_info["locality"],
            images_dir=Path(sample_info["images_dir"]),
            images=sample_info["images"],
            acquisition=sample_info.get("acquisition"),
            acquisition_details=sample_info.get("acquisition_details"),
            identifications=sample_info.get("identifications"),
            modern=sample_info.get("modern", False),
        )

    @staticmethod
    def from_json(json_file: Path) -> List["Sample"]:
        with open(json_file, "r") as f:
            samples_info = json.load(f)
        samples = []
        for sample_id, sample_info in samples_info.items():
            if sample_info.get("batch"):
                batch_images = sample_info["images"]
                batch_images_dir = Path(sample_info["images_dir"])
                locality = sample_info.get("locality")
                lowest_taxa = sample_info.get("lowest_taxa")
                acquisition = sample_info.get("acquisition")
                acquisition_details = sample_info.get("acquisition_details")
                for i, item in enumerate(sample_info["items"], start=1):
                    samples.append(Sample(
                        sample_id=f"{sample_id}_{i}",
                        lowest_taxa=lowest_taxa,
                        locality=locality,
                        images_dir=Path(item["images_dir"]),
                        images=item["images"],
                        batch_images_dir=batch_images_dir,
                        batch_images=batch_images,
                        acquisition=acquisition,
                        acquisition_details=acquisition_details,
                        identifications=sample_info.get("identifications"),
                    ))
            else:
                samples.append(Sample._from_dict(sample_id, sample_info))
        for sample in samples:
            sample._check_shows()
        return samples

    def _check_shows(self) -> None:
        """Every section this specimen is filed under must have a photograph of it.

        Annotating the photographs of a specimen is how a slab with two fossils stops
        showing both sets of photographs in both sections. Miss one of its taxa while
        doing it and that taxon's section would be left with an empty card, so the
        build stops here rather than shipping one.
        """
        annotated = [img for img in self.images if "shows" in img]
        if not annotated:
            return
        shown = {taxon for img in annotated for taxon in img["shows"]}
        shown.update(key for img in self.images if "shows" not in img for key in self.section_keys)
        missing = [key for key in self.section_keys if key not in shown]
        if missing:
            raise ValueError(
                f"{self.sample_id}: no photograph shows {', '.join(missing)}, "
                f"though the specimen is filed under it"
            )
        unknown = shown - set(self.section_keys)
        if unknown:
            raise ValueError(
                f"{self.sample_id}: a photograph claims to show {', '.join(sorted(unknown))}, "
                f"which the specimen is not filed under"
            )

    def is_taxon(self, taxon: str) -> bool:
        if isinstance(self.lowest_taxa, list):
            return taxon in self.lowest_taxa
        return self.lowest_taxa == taxon

    def is_unknown(self) -> bool:
        if isinstance(self.lowest_taxa, list):
            return None in self.lowest_taxa
        return not bool(self.lowest_taxa)

def absolute_url(rel_path: str) -> str:
    """Absolute production URL for a site-root-relative path (percent-encoded)."""
    return f"{BASE_URL}/{urllib.parse.quote(rel_path)}"

SAMPLES = Sample.from_json(SITE_ROOT / "jsondata/samples_info.json")
# What the counts, ages and timelines are about; modern shells are shown apart.
FOSSILS = [sample for sample in SAMPLES if not sample.modern]
JINJA_ENV = jinja2.Environment(
    loader=jinja2.FileSystemLoader(SITE_ROOT / "pyscripts/site_generator/templates"),
    keep_trailing_newline=True,
)

# Age quantities are formatted in one place and called from the templates, which
# each used to carry their own copy of the "X–Y million years ago" logic.
JINJA_ENV.globals["format_age"] = lambda age, lang: format_age(age, lang)
# The same age in three pieces, for the card rail that sets the figure large and
# the interval small under it.
JINJA_ENV.globals["age_figure"] = lambda age, lang: age_figure(age, lang)
JINJA_ENV.globals["age_unit"] = lambda age, lang: age_unit(age, lang)
JINJA_ENV.globals["age_interval_name"] = lambda age, lang: age_interval_name(age, lang)
JINJA_ENV.globals["age_periods"] = lambda age: age_periods(age)
# Templates hold page paths (a taxon's "path", a recently-updated page's "url");
# doc_url turns one into the address it is served at.
JINJA_ENV.globals["doc_url"] = doc_url
# A specimen with two fossils on it is shown in two sections; each gets the
# photographs that caught its own fossil.
JINJA_ENV.globals["images_showing"] = lambda images, taxa: images_showing(images, taxa)
# The photographs a group's card leads with, one per specimen.
JINJA_ENV.globals["card_previews"] = lambda samples, taxon: card_previews(samples, taxon)
# The labels a template writes itself: the badge that repeats within a page, the
# cookie banner that no page lists in its `keys`.
JINJA_ENV.globals["ui_string"] = ui_string


def strip_x(ma: float, bands: List[Dict]) -> float:
    """Where an age sits on the taxon page's time strip, in percent.

    Every interval gets the same width and the age is linear within its own, so the
    Cenozoic epochs most of the collection is dated to are as legible as the Cambrian.
    `bands` run oldest first.
    """
    n = len(bands)
    if ma >= bands[0]["from"]:
        return 0.0
    for i, band in enumerate(bands):
        if band["to"] <= ma <= band["from"]:
            return round((i + (band["from"] - ma) / (band["from"] - band["to"])) / n * 100, 3)
    return 100.0


JINJA_ENV.globals["strip_x"] = strip_x
# A locality's name where a template needs it more than once (the strip's markers).
JINJA_ENV.globals["locality_name"] = lambda loc_id, lang: (
    get_localities_info().get(loc_id, {}).get("name", {}).get(lang)
    or get_localities_info().get(loc_id, {}).get("name", {}).get("en", loc_id))


@functools.lru_cache(maxsize=32)
def asset_version(path: str) -> str:
    """A short hash of a script or stylesheet, to hang on its URL.

    Nothing on this site is versioned, which is fine for assets that change with the
    page that uses them and wrong for one whose whole job is behaviour: a browser
    holding yesterday's copy of a script runs yesterday's bugs against today's markup,
    and there is no way to tell from the outside. Used where that has actually bitten.
    """
    try:
        return hashlib.sha256((SITE_ROOT / path).read_bytes()).hexdigest()[:8]
    except OSError:
        return "0"


JINJA_ENV.globals["asset_version"] = asset_version

_LOCALITIES_INFO: Optional[Dict] = None
_TAXON_ANCESTORS: Optional[Dict[str, List[str]]] = None
_TAXON_SAMPLE_COUNTS: Optional[Dict[str, int]] = None
_TAXA_NAMES: Optional[Dict[str, Dict[str, str]]] = None


def display_names(lang: str) -> Dict[str, str]:
    """Every name a page can put on screen, in one lookup.

    Taxon names come from taxonomy.json and the rest of the interface from dict.json,
    and nothing resolves a taxon out of dict.json alone: doing so is what left a taxon
    the tree knew about but the dictionary did not — every taxon added since the names
    moved — showing its bare key in the breadcrumb trail. Mirrors the merge
    language.js performs on the browser side.
    """
    return {**build_taxa_names()[lang], **GLOBAL_DICT[lang]}


def build_breadcrumbs(
    taxon_path: List[str], page_prefix: str, lang: str = DEFAULT_LANG
) -> List[Dict]:
    """The taxon trail header.js used to derive from window.location.pathname.

    `taxon_path` is the chain of taxon keys from the top-level kingdom down to the
    page's own taxon, which is exactly the directory chain under tree/. Links point at
    the same language as the page they sit on, so a reader never falls out of their
    language by walking back up the tree.
    """
    icons = get_resolved_taxon_icons()
    d = display_names(lang)
    # A taxon a partial language has not named yet gets that language's marker, the
    # same as everywhere else it would appear. The key itself is never a label: it is
    # the English directory name, which reads as a bug in every language.
    fallback = LANGUAGES[lang].get("marker", "") if lang in PARTIAL_LANGS else ""
    return [
        {
            "key": key,
            "label": d.get(key) or fallback or key,
            "href": f"{page_prefix}tree/" + "/".join(taxon_path[: i + 1]) + f"/{key}",
            "icon": icons.get(key),
            "current": i == len(taxon_path) - 1,
        }
        for i, key in enumerate(taxon_path)
    ]


def _empty_element_pattern(key: str) -> re.Pattern:
    """Match an element carrying `id="key"` that has no content of its own.

    "No content" includes whitespace-only, because templates routinely put the closing
    tag on its own line:

        <span id="taallalt-recent" class="recent-update-title">
        </span>

    Anything with real text survives untouched, so re-running the generator is
    idempotent: a filled element no longer matches.
    """
    return re.compile(
        r'(<(?P<tag>[a-zA-Z0-9]+)(?=[\s>])[^<>]*\sid="'
        + re.escape(key)
        + r'"[^<>]*>)\s*</(?P=tag)>'
    )


def _text_element_pattern(key: str) -> re.Pattern:
    """Match an element carrying `id="key"` whose content is plain text.

    Elements that wrap further markup (the age line assembles several keyed spans of
    its own) are deliberately not matched: only a leaf whose whole body is one string
    is comparable with the translation that belongs in it.
    """
    return re.compile(
        r'<(?P<tag>[a-zA-Z0-9]+)(?=[\s>])[^<>]*\sid="'
        + re.escape(key)
        + r'"[^<>]*>(?P<body>[^<>]*)</(?P=tag)>'
    )


def prefill_translations(page_html: str, translations: Dict, lang: str) -> str:
    """Write `lang`'s text into the empty id-keyed elements of a rendered page.

    Mirrors updatePageKeys() in scripts/language.js: it fills exactly the ids listed in
    the page's own `keys` attribute, and resolves each from the page dict first, falling
    back to the shared dict.json over the taxon names derived from taxonomy.json (the
    same precedence language.js builds globalDict with) — and, for a language still
    marked partial, to that language's marker, so a gap shows up as "[αμετάφραστο]"
    rather than as blankness. Only empty elements are rewritten, so the pass is
    idempotent.
    """
    keys_attr = re.search(r'\skeys="([^"]*)"', page_html)
    if not keys_attr:
        return page_html
    lookup = {**display_names(lang), **translations}
    marker = LANGUAGES[lang].get("marker", "") if lang in PARTIAL_LANGS else ""

    for key in filter(None, keys_attr.group(1).split(",")):
        value = lookup.get(key)
        if not isinstance(value, str):
            value = marker  # empty string for a language with no gaps to mark
        if not value:
            continue
        escaped = linkify_citations(html_lib.escape(value, quote=False), lang)
        page_html, filled = _empty_element_pattern(key).subn(
            lambda m: f'{m.group(1)}{escaped}</{m.group("tag")}>', page_html, count=1
        )
        if not filled:
            _assert_not_frozen(page_html, key, escaped, lang)
    return page_html


_MD_LINK = re.compile(r'\[([^\]]+)\]\((https?://[^)\s"]+)\)')
# Site-internal target: a sibling page key, a relative path like ../cavoliniidae/cavoliniidae.html,
# or a root path like /journal/cy7-identification.
_INTERNAL_TARGET = r'(?:/|(?:\.\./)*)[a-z0-9_-]+(?:/[a-z0-9_-]+)*(?:\.html)?'
_MD_SIBLING_LINK = re.compile(r'\[([^\]]+)\]\((' + _INTERNAL_TARGET + r')\)')


def linkify_citations(escaped: str, lang: str, root: str = "/") -> str:
    """Turn [label](https://…) and [label](internal page) into links; mirrors language.js.
    Root paths (/journal/…) go to `lang`'s mirror under `root`."""
    linked = _MD_LINK.sub(r'<a href="\2" target="_blank" rel="noopener">\1</a>', escaped)

    def internal(m: re.Match) -> str:
        href = m.group(2)
        if href.startswith("/"):
            href = root + lang_dir(lang) + href.lstrip("/")
        return f'<a href="{href}">{m.group(1)}</a>'

    return _MD_SIBLING_LINK.sub(internal, linked)


def _assert_not_frozen(page_html: str, key: str, expected: str, lang: str) -> None:
    """Fail the build on a keyed element that ships text no reader will ever see fixed.

    A template that hardcodes text inside an element listed in its `keys` attribute
    used to be harmless: updatePageKeys() overwrote every one of them on load. It no
    longer does — language.js skips that repaint while the page is being read in the
    language it was generated in — so such an element is frozen at whatever the
    template happened to say, in whatever language it happened to say it. Only empty
    elements are filled here, so the mismatch is otherwise silent.
    """
    match = _text_element_pattern(key).search(page_html)
    if match is None or match.group("body").strip() == expected.strip():
        return
    raise ValueError(
        f'Element id="{key}" hardcodes "{match.group("body").strip()}" but the {lang} '
        f'translation is "{expected}". Leave the element empty in the template: '
        "prefill_translations fills it per language, and language.js no longer "
        "repaints it in the language the page was generated in."
    )


def generate_chrome_fallback_files():
    """Write templates/header.html and templates/footer.html as finished HTML.

    Every generated page now includes the chrome at build time, so nothing fetches
    these any more — except the language fragments under journal/, which carry an
    empty container so they stay viewable on their own. Those are served from arbitrary depths, so the links are root-absolute
    exactly as the JavaScript used to build them.
    """
    out_dir = SITE_ROOT / "templates"
    out_dir.mkdir(exist_ok=True)
    context = chrome_context("/")
    for name in ("header.html", "footer.html"):
        (out_dir / name).write_text(JINJA_ENV.get_template(name).render(**context))


def write_app_page(rel_path: str, page_html: str, json_file: Path, page_json: str) -> None:
    """Write a page that keeps one URL and switches language in place.

    The quiz holds your progress and the map holds your filters, both in memory, so
    sending the reader to a sibling URL to change language would throw that away. These
    keep the single-URL, repaint-in-place behaviour the whole site used to have. Nothing
    is lost to search: their own text is a handful of UI strings, and the localities the
    map plots each have their own page, indexed in every language.
    """
    json_file.write_text(page_json)
    translations = json.loads(page_json).get(DEFAULT_LANG, {})
    (SITE_ROOT / rel_path).write_text(
        prefill_translations(page_html, translations, DEFAULT_LANG)
    )


def write_page(
    rel_path: str,
    render_html,
    json_file: Optional[Path] = None,
    page_json: Optional[str] = None,
) -> None:
    """Write one finished HTML file per language, plus the shared translation JSON.

    `rel_path` is the default-language, site-root-relative path (e.g.
    "tree/animalia/mollusca/mollusca.html"). That file is written at the site root and
    the other languages are written into their own mirror of the same path, each
    carrying its own text, its own chrome and links that stay in-language.
    `render_html(lang)` renders the template for one language.

    The JSON is written once and shared by every language: it is what the client-side
    pieces no template can pre-render read from — lightbox captions, the sidebar tree,
    locality strings.
    """
    translations = {}
    if page_json is not None:
        json_file.write_text(page_json)
        translations = json.loads(page_json)

    for lang, variant_path in lang_variants(rel_path).items():
        out = SITE_ROOT / variant_path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(prefill_translations(render_html(lang), translations.get(lang, {}), lang))


def get_taxon_ancestors() -> Dict[str, List[str]]:
    """The ancestor chain of every taxon, including itself. Read once."""
    global _TAXON_ANCESTORS
    if _TAXON_ANCESTORS is None:
        with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
            _TAXON_ANCESTORS = build_taxon_ancestors_map(json.load(f))
    return _TAXON_ANCESTORS


def images_showing(images: List[dict], taxa: List[Optional[str]]) -> List[dict]:
    """The images that show any of `taxa`.

    An image says what it shows with a "shows" list; one that does not is an overview
    and stands for the whole specimen, so it is kept for every section. A sample whose
    photographs are not annotated at all therefore reads exactly as it did.
    """
    wanted = set(taxa)
    return [img for img in images if "shows" not in img or wanted & set(img["shows"])]


def card_previews(samples: List['Sample'], taxon: str, limit: int = 6) -> List[dict]:
    """Up to `limit` photographs to show on a group's card, breadth first.

    One photograph from each specimen before a second from any of them, so a card
    standing for four specimens shows four different fossils rather than four
    views of the first one. A group holding a single specimen falls back to that
    specimen's other views, and a card with one photograph is a card with one
    photograph: the layout gives it the whole width rather than padding it out.

    Only the photographs that caught the fossil the card is about, via taxa_under,
    which answers for a taxon page's ancestor sections and a locality page's own
    sections alike.

    The block is a grid, so it takes the counts a grid can fill without a hole:
    one, two, four or six. Five photographs are shown as four and three as two,
    which is a better preview than a gap where the missing one would be.
    """
    per_sample = [images_showing(s.preview_images, s.taxa_under(taxon)) for s in samples]
    out: List[dict] = []
    for depth in range(max((len(imgs) for imgs in per_sample), default=0)):
        for imgs in per_sample:
            if depth < len(imgs):
                out.append(imgs[depth])
                if len(out) == limit:
                    return out
    whole = max(n for n in (0, 1, 2, 4, 6) if n <= len(out))
    return out[:whole]


def get_localities_info() -> Dict:
    global _LOCALITIES_INFO
    if _LOCALITIES_INFO is None:
        with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
            _LOCALITIES_INFO = json.load(f)["localities"]
    return _LOCALITIES_INFO


def get_taxon_sample_counts() -> Dict[str, int]:
    """Per-taxon sample counts, including descendants. Used for subtaxa badges."""
    global _TAXON_SAMPLE_COUNTS
    if _TAXON_SAMPLE_COUNTS is not None:
        return _TAXON_SAMPLE_COUNTS
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    ancestors_map = build_taxon_ancestors_map(taxonomy_info)
    counts: Dict[str, int] = {}
    for sample in FOSSILS:
        taxa = sample.lowest_taxa if isinstance(sample.lowest_taxa, list) else [sample.lowest_taxa]
        for taxon in taxa:
            if taxon is None:
                continue
            for ancestor in ancestors_map.get(taxon, [taxon]):
                counts[ancestor] = counts.get(ancestor, 0) + 1
    _TAXON_SAMPLE_COUNTS = counts
    return counts


_SUBDIVISION_FLAGS = {
    # UK subdivision tag sequences: 🏴 + tag chars for "gb-{sub}" + cancel tag
    "en": "\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F",
    "sc": "\U0001F3F4\U000E0067\U000E0062\U000E0073\U000E0063\U000E0074\U000E007F",
    "wl": "\U0001F3F4\U000E0067\U000E0062\U000E0077\U000E006C\U000E0073\U000E007F",
}


def country_to_flag_emoji(code: str) -> str:
    """Country/subdivision code → flag emoji.

    Handles standard ISO 3166-1 alpha-2 codes via regional indicators, plus
    UK subdivisions (en/sc/wl) using tag sequences (England/Scotland/Wales flags).
    """
    if not code:
        return ""
    if code in _SUBDIVISION_FLAGS:
        return _SUBDIVISION_FLAGS[code]
    if len(code) != 2 or not code.isalpha():
        return ""
    return "".join(chr(0x1F1E6 + ord(c.upper()) - ord('A')) for c in code)


def build_subtaxa_meta(subtaxa: Optional[Dict]) -> Dict[str, Dict]:
    """For each subtaxon: rank, sample_count (incl. descendants), extinct.

    Rank "species" is collapsed to None so it doesn't render a separate badge
    (species name itself carries the rank-level information).
    """
    if not subtaxa:
        return {}
    counts = get_taxon_sample_counts()
    out: Dict[str, Dict] = {}
    for sub_id, sub in subtaxa.items():
        rank = sub.get("rank")
        if rank == "species":
            rank = None
        out[sub_id] = {
            "rank": rank,
            "sample_count": counts.get(sub_id, 0),
            "extinct": bool(sub.get("extinct", False)),
        }
    return out


def build_locality_meta(locality_ids: List[str]) -> Dict[str, Dict]:
    """For each locality id: country code, flag emoji, formation presence flag.

    The translated strings (age, formation, name) are rendered into the per-page
    JSON via the json template; this dict carries only the language-agnostic data.
    """
    localities = get_localities_info()
    out: Dict[str, Dict] = {}
    for loc_id in locality_ids:
        info = localities.get(loc_id, {})
        country = info.get("country", "")
        out[loc_id] = {
            "country": country,
            "flag_emoji": country_to_flag_emoji(country),
            "has_formation": bool(info.get("formation")),
            "has_age": bool(info.get("age", {}).get("period")),
            "period_color": ics_period_color(info.get("age", {}).get("period")),
            "period_spine": period_strip(info.get("age", {}).get("period"), "to bottom"),
        }
    return out


# Epochs and sub-periods used in geochronology.json that the ICS period table
# doesn't list; each maps to the period that contains it, so every dated locality
# resolves to a colour.
@functools.lru_cache(maxsize=1)
def _ics() -> Dict:
    with open(SITE_ROOT / "jsondata/ics_periods.json", "r") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def ics_periods() -> List[Dict]:
    """The Phanerozoic periods, oldest first."""
    return sorted(_ics()["periods"], key=lambda p: -p["from"])


@functools.lru_cache(maxsize=1)
def ics_bands() -> List[Dict]:
    """What the chart actually draws, at the granularity the collection is dated to.

    Localities name epochs as often as periods — Pliocene, Miocene, Eocene and
    Pleistocene account for eleven of the twenty-four — so a chart of periods
    alone answers "Pliocene" with "Neogene", which is a different word for a
    different thing. Where a period is subdivided in ics_periods.json its epochs
    replace it; the rest keep their period band, which is the granularity those
    localities are dated to anyway.
    """
    epochs = _ics().get("epochs", [])
    subdivided = {e["parent"] for e in epochs}
    bands = [p for p in _ics()["periods"] if p["key"] not in subdivided] + epochs
    return sorted(bands, key=lambda b: -b["from"])


def deep_time_span(locality_ids: List[str], lang: str = DEFAULT_LANG) -> Optional[Dict]:
    """The chart of geological time to draw beside a page, cropped to its subject.

    Drawn across the whole Phanerozoic, a page's own span is a hairline: the
    Lower Jurassic of Charmouth is 9 Ma out of 539, under two percent, which
    registers as a line rather than a range. So the chart is a window around the
    span rather than the whole chart — wide enough to place it among named
    intervals, narrow enough that it reads as a width.

    Taxon pages draw the vertical rail instead, which has its own builder; this is
    what a locality page shows.

    Returns None when nothing in the set carries a numeric age, so the chart is
    omitted rather than drawn over a guess.
    """
    localities = get_localities_info()
    bands = ics_bands()
    total = max(b["from"] for b in bands)
    by_key = {b["key"]: b for b in bands}

    # Five localities carry a single approximate age ("about": 54.5) rather than
    # a range, and one — Taallalt — is the only locality some taxa have, so those
    # pages had no chart at all. A point is a real thing to draw: it is marked as
    # a point rather than widened into a range the data does not claim.
    bounds, points = [], []
    for loc_id in locality_ids:
        locality = localities.get(loc_id, {})
        # The "unknown locality" placeholder is recorded as 600–0 Ma, meaning "no
        # idea", and one sample filed under it stretched a taxon's span across the
        # whole chart — Bivalvia claimed 600–0 Ma on the strength of a single
        # undated shell. It is not a place, and the absence of coordinates is
        # already how the homepage counts decide that; the same test here. Its
        # specimens are still listed, they just do not date anything.
        if "coords_lat" not in locality:
            continue
        age = locality.get("age", {})
        if age.get("from") is not None and age.get("to") is not None:
            bounds.append((float(age["from"]), float(age["to"])))
        elif age.get("about") is not None:
            points.append(float(age["about"]))
        elif age.get("period") in by_key:
            # No numbers at all, but a named interval is a range: use its bounds,
            # which is exactly the precision the locality has.
            band = by_key[age["period"]]
            bounds.append((float(band["from"]), float(band["to"])))
    if not bounds and not points:
        return None

    # A page showing both kinds spans everything it knows about.
    is_point = not bounds and len(set(points)) == 1
    oldest = max([b[0] for b in bounds] + points)
    youngest = min([b[1] for b in bounds] + points)

    # The window. Snapping it to whole interval boundaries was tried first and
    # does not work: a two-million-year span inside the Miocene still ends up
    # drawn against the whole Neogene and reads as a line. The window is
    # proportional — one and a half span-widths of padding either side — which
    # puts the span at a quarter of the chart whatever its size, and the bands
    # are clipped to it. Clamped to the ends of the Phanerozoic, so a very old
    # or very recent span simply sits against one edge.
    span = oldest - youngest
    if span <= 0:
        # A single point has no width to scale a window from, so the containing
        # interval provides one: three quarters of it either side, which puts the
        # point in the middle with its neighbours named around it.
        containing = next((b for b in bands if b["from"] >= oldest >= b["to"]), None)
        reach = (containing["from"] - containing["to"]) * 0.75 if containing else total * 0.05
    else:
        reach = span * 1.5
    win_from = min(oldest + reach, total)
    win_to = max(youngest - reach, 0.0)
    win_span = win_from - win_to

    # Roughly how many characters fit in a band, for choosing a label. The chart
    # is at most 640px and the label is 9px monospace, so a character is about
    # 5.4px; two characters' worth is left as breathing room.
    chart_px = 640.0
    char_px = 5.4

    # One unit for the whole chart, chosen from its oldest end, so the two ends of
    # the same scale are never in different units. The short forms are used here
    # rather than "million years ago": these are axis labels, not sentences.
    thousands = win_from < 1.0
    unit = GLOBAL_DICT[lang].get("ka-unit" if thousands else "ma-unit", "Ma")
    scale = 1000.0 if thousands else 1.0

    def tidy(v: float) -> str:
        """201.0 → "201", 5.33 → "5.33". Ages come out of the JSON as ints and
        floats interchangeably and a trailing .0 reads as false precision."""
        return f"{v:g}"

    def scaled(v: float) -> str:
        return tidy(round(v * scale, 3 if thousands else 6))

    def scaled_edge(v: float) -> str:
        """The window's own ends, to three significant figures.

        These are not measurements — the window is the page's span plus padding —
        so printing "304.95 ka" claims a precision the number does not have. The
        interval bounds inside the chart keep their real values."""
        x = v * scale
        if x <= 0:
            return "0"
        digits = max(0, 3 - len(f"{int(x)}") if x >= 1 else 3)
        return tidy(round(x, digits))

    drawn = []
    for band in bands:
        top = min(band["from"], win_from)
        bottom = max(band["to"], win_to)
        if top <= bottom:
            continue  # entirely outside the window
        width = (top - bottom) / win_span * 100
        name = GLOBAL_DICT[lang].get(band["key"]) or band["key"].capitalize()
        budget = int(width / 100 * chart_px / char_px) - 2
        # As much of the name as fits: the whole thing, then the abbreviation,
        # then nothing rather than something clipped mid-word.
        abbr = band_abbrs(lang).get(band["key"], band.get("abbr", ""))
        if budget >= len(name):
            label = name
        elif budget >= len(abbr):
            label = abbr
        else:
            label = ""
        drawn.append({**band, "width": width, "label": label, "name": name,
                      "ink": label_ink(band.get("color")),
                      "range": f"{scaled(band['from'])}–{scaled(band['to'])} {unit}"})

    # The range row draws one object in two weights: the thin line is the whole
    # known range, the thick piece on it is the part the collection reaches. Which
    # is which is then a matter of looking — the thick piece also sits directly
    # under the outline on the bands — instead of reading a label. The thick piece
    # is placed at the collection's own span rather than clipped to the line, so a
    # specimen dated outside the range sits visibly off it, which is a thing to
    # see rather than hide.
    return {
        "from": scaled(oldest),
        "to": scaled(youngest),
        "unit": unit,
        "is_point": is_point,
        "periods": drawn,
        "window_from": scaled_edge(win_from),
        "window_to": scaled_edge(win_to),
        "cropped": win_from < total or win_to > 0,
        "left": max((win_from - oldest) / win_span * 100, 0.0),
        "width": min(max(span, 0.0) / win_span * 100, 100.0),
    }


@functools.lru_cache(maxsize=1)
def taxon_age_map() -> Dict[str, Tuple[float, float]]:
    """Every taxon's own fossil range, by id, out of taxonomy.json."""
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        tree = json.load(f)
    out: Dict[str, Tuple[float, float]] = {}

    def walk(nodes: Dict) -> None:
        for name, node in nodes.items():
            age = node.get("age")
            if age and age.get("from") is not None and age.get("to") is not None:
                out[name] = (float(age["from"]), float(age["to"]))
            walk(node.get("subtaxa") or {})

    walk(tree)
    return out


def derived_locality_ages(samples_by_locality: Dict[str, List["Sample"]],
                          taxon: Optional[str] = None) -> Dict[str, Tuple[float, float]]:
    """What the specimens from a derived locality can actually be dated to.

    Ulrome and Chapel St Leonards are glacial till: the fossils in them are not in
    situ, and the recorded 359–66 Ma is the bracket of the rocks the ice carried
    them from, not an interval anything lived through there. The specimen itself is
    what dates it — a Siphonodendron in till is Carboniferous wherever the till is —
    so the bracket is narrowed by what each specimen was identified as, and the
    union of those is what the locality contributes. A locality whose specimens are
    unidentified keeps the whole bracket, which is all that is known about it.
    """
    localities = get_localities_info()
    ages = taxon_age_map()
    out: Dict[str, Tuple[float, float]] = {}
    for loc_id, samples in samples_by_locality.items():
        locality = localities.get(loc_id, {})
        if not locality.get("derived"):
            continue
        age = locality.get("age", {})
        if age.get("from") is None or age.get("to") is None:
            continue
        older, younger = float(age["from"]), float(age["to"])
        spans = []
        for sample in samples:
            # Only what this page is about. A slab from the till can carry a Gryphaea
            # beside a Cardinia, and on the Cardinia page the Gryphaea's range is not
            # what dates the specimen — it made the mark reach past the very line it
            # was supposed to sit inside.
            if taxon:
                named = sample.taxa_under(taxon)
            else:
                low = sample.lowest_taxa
                named = low if isinstance(low, list) else [low]
            for name in named:
                if not name or name not in ages:
                    continue
                top, bottom = ages[name]
                overlap = (min(older, top), max(younger, bottom))
                if overlap[0] > overlap[1]:
                    spans.append(overlap)
        if spans:
            out[loc_id] = (max(s[0] for s in spans), min(s[1] for s in spans))
    return out


def subtree_ranges(taxon: str) -> List[Tuple[float, float, bool]]:
    """When the collection's specimens of this taxon's subgroups are from.

    Not the subgroups' own fossil ranges: on the Sclerorhynchiformes page that put a
    grey band across 125–66 Ma when every sawskate below it in the collection is a
    Kem Kem tooth from a six-million-year window. This is a collection, and what its
    pages are about is what it holds — so a subgroup shows up here where its
    specimens do, on the same footing as the page's own, and greyed because they
    live on the subgroups' pages rather than this one.

    Drawn on the taxon's own line rather than on lines of their own: a row per
    descendant is a hundred and seven rows on the Animalia page. Merged per locality
    so a gap stays a gap, and dated the same way anything else is - by the locality,
    or for glacial till by what the specimen was identified as.
    """
    ancestors = get_taxon_ancestors()
    localities = get_localities_info()
    below = [sample for sample in FOSSILS
             if not sample.is_taxon(taxon)
             and any(taxon in ancestors.get(key, []) for key in sample.section_keys)]
    if not below:
        return []
    by_locality = group_by_locality(below)
    narrowed = derived_locality_ages(by_locality, taxon)
    spans: List[Tuple[float, float, bool]] = []
    for loc_id, samples in by_locality.items():
        locality = localities.get(loc_id, {})
        if "coords_lat" not in locality:
            continue
        carried = bool(locality.get("derived"))
        if loc_id in narrowed:
            spans.append((*narrowed[loc_id], carried))
            continue
        age = locality.get("age", {})
        if age.get("from") is not None and age.get("to") is not None:
            spans.append((float(age["from"]), float(age["to"]), carried))
        elif age.get("about") is not None:
            spans.append((float(age["about"]), float(age["about"]), carried))
    # Merged within their kind, never across it: a till bracket swallowing a dated
    # locality would hand a specimen a provenance it does not have.
    merged: List[List] = []
    for older, younger, carried in sorted(spans, key=lambda s: (s[2], -s[0])):
        if (merged and merged[-1][2] == carried
                and younger <= merged[-1][0] and older >= merged[-1][1]):
            merged[-1] = [max(merged[-1][0], older), min(merged[-1][1], younger), carried]
        else:
            merged.append([older, younger, carried])
    return [(m[0], m[1], m[2]) for m in sorted(merged, key=lambda m: -m[0])]


def deep_time_rail(locality_ids: List[str], lang: str = DEFAULT_LANG,
                   age_range: Optional[Dict] = None,
                   subtree: Optional[List[Tuple[float, float, bool]]] = None,
                   derived: Optional[Dict[str, Tuple[float, float]]] = None) -> Optional[Dict]:
    """Data for the taxon time strip, shared with the earlier vertical rail.

    Includes ICS bands and translated names, the taxon's and subgroups' ranges,
    and each locality's span in page order, oldest first. The time-strip template
    projects these ages into equal-width intervals using strip_x().

    Returns None on a page with no dated locality and no range, like the bar.
    """
    localities = get_localities_info()
    by_key = {b["key"]: b for b in ics_bands()}
    derived = derived or {}
    entries = []
    for loc_id in locality_ids:
        locality = localities.get(loc_id, {})
        if "coords_lat" not in locality:
            continue  # the "unknown locality" placeholder dates nothing
        age = locality.get("age", {})
        older = younger = None
        if loc_id in derived:
            older, younger = derived[loc_id]
        elif age.get("from") is not None and age.get("to") is not None:
            older, younger = float(age["from"]), float(age["to"])
        elif age.get("about") is not None:
            older = younger = float(age["about"])
        elif age.get("period") in by_key:
            band = by_key[age["period"]]
            older, younger = float(band["from"]), float(band["to"])
        if older is None:
            continue
        entries.append({
            "id": loc_id,
            "from": older,
            "to": younger,
            "point": older == younger,
            "color": ics_period_color(age.get("period")),
            # The pin's ring and stem paint: the colour, or a span's strips.
            "strip": period_strip(age.get("period")),
            "stem": period_strip(age.get("period"), "to bottom"),
            # A derived locality is drawn as an outline and never zoomed to: its
            # bracket is wide by nature and would take the scale with it.
            "derived": bool(locality.get("derived")),
        })
    if not entries and not age_range:
        return None
    return {
        "unit": GLOBAL_DICT[lang].get("ma-unit", "Ma"),
        "range": ({"from": float(age_range["from"]), "to": float(age_range["to"])}
                  if age_range else None),
        "subtaxa": [{"from": older, "to": younger, "derived": carried}
                    for older, younger, carried in (subtree or [])],
        # The three names, so the rail can say what its own marks are: on a phone
        # there is no hover to explain them and no room for a standing key.
        "subtaxa_label": GLOBAL_DICT[lang].get("deep-time-subtaxa") or LANGUAGES[lang].get("marker", ""),
        "derived_label": GLOBAL_DICT[lang].get("deep-time-derived") or LANGUAGES[lang].get("marker", ""),
        "range_label": GLOBAL_DICT[lang].get("deep-time-range") or LANGUAGES[lang].get("marker", ""),
        "here_label": GLOBAL_DICT[lang].get("deep-time-here") or LANGUAGES[lang].get("marker", ""),
        "now_label": GLOBAL_DICT[lang].get("deep-time-today") or LANGUAGES[lang].get("marker", ""),
        "localities": entries,
        "bands": [
            {"key": b["key"], "color": b["color"],
             "abbr": band_abbrs(lang).get(b["key"], b.get("abbr", "")),
             "name": GLOBAL_DICT[lang].get(b["key"]) or b["key"].capitalize(),
             "ink": label_ink(b.get("color")),
             "from": b["from"], "to": b["to"]}
            for b in ics_bands()
        ],
    }


@functools.lru_cache(maxsize=8)
def band_abbrs(lang: str) -> Dict[str, str]:
    """Short forms of the interval names, in the language they are written in.

    ics_periods.json carries the commission's own abbreviations - Cm, O, S, Pg - and
    those are an English convention, so a Greek page was labelling its bands in Latin
    letters. Where a name is translated the short form is cut from it instead: three
    letters and a full stop, which is how Greek abbreviates.

    Cut blind, two of them collide - Πλειόκαινο and Πλειστόκαινο are both "Πλε." and
    they sit next to each other on the chart - so a colliding pair is extended to one
    letter past where the names diverge, which gives Πλειόκ. and Πλειστ.
    """
    names = {}
    for band in ics_bands():
        localized = GLOBAL_DICT[lang].get(band["key"]) or band["key"].capitalize()
        names[band["key"]] = (band, localized)

    def cut(name: str, length: int) -> str:
        if len(name) <= length + 1:
            return name
        short = name[:length]
        while short and unicodedata.combining(short[-1]):
            short = short[:-1]
        return f"{short}."

    out: Dict[str, str] = {}
    for key, (band, name) in names.items():
        if name == band["key"].capitalize():
            out[key] = band.get("abbr", "")  # untranslated: the chart's own
            continue
        length = 3
        rivals = [other for other_key, (_, other) in names.items()
                  if other_key != key and other[:3] == name[:3]]
        for rival in rivals:
            diverge = next((i for i in range(min(len(name), len(rival)))
                            if name[i] != rival[i]), min(len(name), len(rival)))
            length = max(length, diverge + 2)
        out[key] = cut(name, length)
    return out


def label_ink(color: Optional[str]) -> str:
    """Black or white for a label sitting on an ICS colour.

    The chart's colours are the commission's own and span from #009270 to #F9F97F, so
    one ink does not read on all of them. Which is better is not a matter of taste:
    black and white give equal WCAG contrast at a relative luminance of 0.179, and
    either side of that one of them wins outright. Only the deepest bands - Triassic
    purple - come out below it.
    """
    if not color or not color.startswith("#") or len(color) != 7:
        return "rgba(0, 0, 0, 0.68)"

    def channel(pair: str) -> float:
        v = int(pair, 16) / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(color[i:i + 2]) for i in (1, 3, 5))
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "rgba(0, 0, 0, 0.72)" if luminance > 0.179 else "rgba(255, 255, 255, 0.94)"


@functools.lru_cache(maxsize=1)
def _ics_colors() -> Dict[str, str]:
    """Every named interval's own colour: periods and epochs alike."""
    data = _ics()
    return {b["key"]: b["color"] for b in data["periods"] + data.get("epochs", [])}


def age_periods(age: Optional[Dict]) -> List[str]:
    """The named intervals of an age, oldest first.

    `period` is one key, or a list of keys when the age spans an interval boundary
    (Pissouri: Pliocene to Pleistocene).
    """
    period = (age or {}).get("period")
    if not period:
        return []
    return period if isinstance(period, list) else [period]


def ics_period_color(period) -> Optional[str]:
    """The official ICS colour for a named interval, or None if it isn't one.

    These are the International Chronostratigraphic Chart's own values, which is
    the point: on this site a colour means "when", and it is not ours to choose.
    An epoch gets its own colour rather than its period's, so a Pliocene locality
    and the Pliocene band on the chart are the same yellow. Undated or vaguely
    dated localities ("άγνωστο", "phanerozoic") get nothing rather than a
    plausible-looking guess, and so does a span: no single colour is its own.
    """
    if not period or isinstance(period, list):
        return None
    return _ics_colors().get(period)


def period_strip(period, direction: str = "to right") -> Optional[str]:
    """A CSS background for a filled shape: one ICS colour, or equal hard-edged strips for a span."""
    colors = [_ics_colors().get(p) for p in age_periods({"period": period})]
    if not colors or None in colors:
        return None
    if len(colors) == 1:
        return colors[0]
    step = 100 / len(colors)
    stops = ", ".join(f"{c} {i * step:.2f}% {(i + 1) * step:.2f}%" for i, c in enumerate(colors))
    return f"linear-gradient({direction}, {stops})"

def group_by_locality(samples: List[Sample]) -> Dict[str, List[Sample]]:
    """Samples grouped by locality, oldest locality first.

    The order used to be whichever locality the first sample happened to belong
    to. Reading down a taxon page is reading forward through time now, which is
    the same direction the chart above it runs, and it means two taxon pages
    covering the same localities list them the same way.
    """
    locality_dict: Dict[str, List[Sample]] = {}
    for sample in samples:
        locality_name = sample.locality
        if locality_name not in locality_dict:
            locality_dict[locality_name] = []
        locality_dict[locality_name].append(sample)

    localities = get_localities_info()

    def oldest_first(loc_id: Optional[str]) -> Tuple[int, float]:
        locality = localities.get(loc_id, {}) if loc_id else {}
        age = locality.get("age", {})
        start = age.get("from", age.get("about"))
        # Undated localities sort last rather than to the beginning of time — and
        # so does the "unknown locality" placeholder, whose recorded 600 Ma would
        # otherwise put it at the top of every page it appears on as though it
        # were the oldest thing in the collection.
        if start is None or "coords_lat" not in locality:
            return (1, 0.0)
        return (0, -float(start))

    return {k: locality_dict[k] for k in sorted(locality_dict, key=oldest_first)}

def mycapitalize(s: str) -> str:
    return "†"+s[1:].capitalize() if s.startswith("†") else s.capitalize()

def truncate_meta_description(long_description: str) -> str:
    # Inline citations are [label](url) in the data; meta tags get the label only.
    long_description = re.sub(r"\[([^\]]+)\]\((?:https?://[^)\s]+|" + _INTERNAL_TARGET + r")\)", r"\1", long_description)
    limit = 160
    if len(long_description) < limit:
        return long_description
    truncated = long_description[:limit]
    last_sentence_end = truncated.rfind('.')
    if last_sentence_end == -1:
        return truncated
    return truncated[:last_sentence_end+1]

def generate_taxonomy_tree_files(cwd: Path, current_taxon: str, taxon_dict: TaxonDict):
    # this method recursively generates cwd / current_taxon.html page with the samples classified under the current taxon
    taxon_samples = [sample for sample in FOSSILS if sample.is_taxon(current_taxon)]
    modern_samples = [sample for sample in SAMPLES if sample.modern and sample.is_taxon(current_taxon)]
    samples_by_locality = group_by_locality(taxon_samples)
    locality_meta = build_locality_meta(list(samples_by_locality.keys()))
    subtaxa_meta = build_subtaxa_meta(taxon_dict.get("subtaxa"))

    html_file = cwd / f"{current_taxon}.html"
    template_html = JINJA_ENV.get_template("taxon.html.template")
    meta_keywords_combined = combine_meta_keywords(taxon_dict.get("meta_keywords", {}))
    taxon_icon = get_resolved_taxon_icons().get(current_taxon)
    # cwd is tree/<kingdom>/…/<current_taxon>, so dropping "tree" leaves the ancestry
    # chain the breadcrumb trail needs.
    relative_parts = cwd.relative_to(SITE_ROOT).parts
    # Breadcrumb links stay inside the language mirror, so they measure up to the
    # language root, which is the depth of the default-language path.
    page_prefix = "../" * len(relative_parts)
    page_path = html_file.relative_to(SITE_ROOT).as_posix()

    def render_taxon(lang: str) -> str:
        return template_html.render(
            **chrome_context(
                breadcrumbs=build_breadcrumbs(list(relative_parts[1:]), page_prefix, lang),
                lang=lang,
                page_path=page_path,
            ),
            samples_by_locality=samples_by_locality,
            modern_samples=modern_samples,
            locality_meta=locality_meta,
            subtaxa_meta=subtaxa_meta,
            dir="/" + cwd.relative_to(SITE_ROOT).as_posix(),
            name_en=taxon_dict["name"]["en"],
            name_el=taxon_dict["name"]["el"],
            subtaxa=taxon_dict["subtaxa"],
            taxon_id=current_taxon,
            taxon_extinct=bool(taxon_dict.get("extinct", False)),
            description_paragraphs=len(taxon_dict["description"]["en"]),
            etymology_paragraphs=len(taxon_dict.get("etymology", {}).get("en", [])),
            meta_description=truncate_meta_description(taxon_dict["description"]["en"][0]),
            meta_keywords=meta_keywords_combined,
            taxon_icon=taxon_icon,
            rail=deep_time_rail(list(samples_by_locality.keys()), lang,
                                taxon_dict.get("age"), subtree_ranges(current_taxon),
                                derived_locality_ages(samples_by_locality, current_taxon)),
            n_specimens=len(taxon_samples),
            n_localities=len(samples_by_locality),
            page_url=absolute_url(page_path),
            og_image=absolute_url(f"images/thumbnails/{taxon_dict['name']['el'].capitalize()}.jpg"),
        )

    json_file = cwd / f"{current_taxon}.json"
    template_json = JINJA_ENV.get_template("taxon.json.template")
    localities_info = get_localities_info()
    taxon_json = template_json.render(
        taxon=taxon_dict,
        samples_by_locality=samples_by_locality,
        to_grc_number=greek_numeral,
        globaldict=GLOBAL_DICT,
        languages=LANGUAGES,
        default_lang=DEFAULT_LANG,
        taxon_id=current_taxon,
        localities_info=localities_info,
        subtaxa_meta=subtaxa_meta,
    )
    write_page(page_path, render_taxon, json_file, taxon_json)

    if taxon_dict["subtaxa"]:
        for sub_taxon, sub_taxon_info in taxon_dict["subtaxa"].items():
            sub_cwd = cwd / sub_taxon
            sub_cwd.mkdir(parents=True, exist_ok=True)
            generate_taxonomy_tree_files(sub_cwd, sub_taxon, sub_taxon_info)

unknown_taxon_dict: TaxonDict = {
    "name": {
        "el": "αταξινόμητα",
        "en": "unclassified",
        "grc": "ἀταξινόμητα"
    },
    "rank": None,
    "description": {
        "el": ["Δείγματα που δεν μπόρεσα να ταξινομήσω σε καμία από τις κατηγορίες. Πιθανόν και να μην είναι απολιθώματα."],
        "en": ["Samples that I could not classify into any of the categories. They may not even be fossils."],
        "grc": ["Δείγματα ἅ οὐκ ἐδυνάμην ταξινομεῖν εἰς τινά τῶν κατηγοριῶν. Πιθανόν δε ἀπολιθώματα αὐτά μη εἶναι."]
    },
    "subtaxa": {},
    "path": "unclassified.html",
}

def generate_unknown_samples_files():
    unknown_samples = [sample for sample in FOSSILS if sample.is_unknown()]
    samples_by_locality = group_by_locality(unknown_samples)
    locality_meta = build_locality_meta(list(samples_by_locality.keys()))

    html_file = SITE_ROOT / f"unclassified.html"
    template_html = JINJA_ENV.get_template("taxon.html.template")
    render_unclassified = lambda lang: template_html.render(
        **chrome_context(lang=lang, page_path="unclassified.html"),
        samples_by_locality=samples_by_locality,
        locality_meta=locality_meta,
        subtaxa_meta={},
        dir="",
        name_en="unclassified",
        name_el="αταξινόμητα",
        subtaxa={},
        taxon_id="unclassified",
        taxon_extinct=False,
        rail=deep_time_rail(list(samples_by_locality.keys()), lang),
        n_specimens=len(unknown_samples),
        n_localities=len(samples_by_locality),
        description_paragraphs=len(unknown_taxon_dict["description"]["el"]),
        etymology_paragraphs=0,
        meta_description=truncate_meta_description(unknown_taxon_dict["description"]["en"][0]),
        page_url=absolute_url("unclassified.html"),
        og_image=absolute_url("images/thumbnails/Αταξινόμητα.jpg"),
    )
    json_file = SITE_ROOT / f"unclassified.json"
    template_json = JINJA_ENV.get_template("taxon.json.template")
    taxon_json = template_json.render(
        taxon=unknown_taxon_dict,
        samples_by_locality=samples_by_locality,
        to_grc_number=greek_numeral,
        globaldict=GLOBAL_DICT,
        languages=LANGUAGES,
        default_lang=DEFAULT_LANG,
        taxon_id="unclassified",
        localities_info=get_localities_info(),
        subtaxa_meta={},
    )
    write_page("unclassified.html", render_unclassified, json_file, taxon_json)

def generate_taxa_info(cwd: Path, current_taxon: str, taxon_dict: TaxonDict) -> Dict[str, str]:
    links = {
        current_taxon: {
            "link": f"{cwd.relative_to(SITE_ROOT)}/{current_taxon}/{current_taxon}",
            "extinct": taxon_dict.get("extinct", False)
        }
    }
    if taxon_dict["subtaxa"]:
        for subtaxon, subtaxon_dict in taxon_dict["subtaxa"].items():
            links.update(generate_taxa_info(cwd / current_taxon, subtaxon, subtaxon_dict))
    return links

def generate_random_samples_json():
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    taxa_info = {}
    for taxon, taxon_dict in taxonomy_info.items():
        cwd = SITE_ROOT / "tree"
        taxa_info.update(generate_taxa_info(cwd, taxon, taxon_dict))
    template_js_script = JINJA_ENV.get_template("random-sample.js.template")
    random_sample_js = template_js_script.render(
        taxa_info = taxa_info,
        samples = SAMPLES,
        default_lang = DEFAULT_LANG,
    )
    (SITE_ROOT / "scripts" / "random-sample.js").write_text(random_sample_js)

def build_taxa_names() -> Dict[str, Dict[str, str]]:
    """Per-language taxon display names derived from taxonomy.json.

    Untranslated (empty) names are omitted so partial languages still fall back to
    their marker.
    """
    global _TAXA_NAMES
    if _TAXA_NAMES is not None:
        return _TAXA_NAMES
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    # Retired taxa get no pages; their names stay for old identification entries.
    with open(SITE_ROOT / "jsondata/taxonomy_retired.json", "r") as f:
        retired_info = json.load(f)
    names_by_lang: Dict[str, Dict[str, str]] = {lang: {} for lang in LANGUAGE_CODES}
    for entry in flat_taxa_list(taxonomy_info) + flat_taxa_list(retired_info):
        for lang in LANGUAGE_CODES:
            name = entry["names"].get(lang) or ""
            if name:
                names_by_lang[lang][entry["key"]] = name.capitalize()
    _TAXA_NAMES = names_by_lang
    return _TAXA_NAMES


def generate_taxa_names_json():
    """Write per-language taxon display names derived from taxonomy.json.

    Breadcrumbs, the sidebar tree and the search box all need a taxon's name away
    from its own page. They read it from here, so taxonomy.json stays the one place
    a taxon is named and dict.json keeps to the interface.
    """
    names_by_lang = build_taxa_names()
    (SITE_ROOT / "jsondata/taxa_names.json").write_text(
        json.dumps(names_by_lang, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

def generate_search_index_json():
    """Write the header search index: every taxon and locality page, with names and keywords.

    search.js does the matching; this only gathers raw text, so normalization lives in one place.
    """
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
        geodata = json.load(f)
    localities, countries = geodata["localities"], geodata["countries"]

    def keywords(entity: Dict) -> List[str]:
        words = [w for lang in LANGUAGE_CODES for w in entity.get("meta_keywords", {}).get(lang, [])]
        return list(dict.fromkeys(words))

    entries = []
    flat = {t["key"]: t for t in flat_taxa_list(taxonomy_info)}
    for key, chain in build_taxon_ancestors_map(taxonomy_info).items():
        node = taxonomy_info[chain[0]]
        for ancestor in chain[1:]:
            node = node["subtaxa"][ancestor]
        entries.append({
            "path": "/tree/" + "/".join(chain) + "/" + key,
            "kind": "taxon",
            "key": key,
            "names": {lang: n.capitalize() for lang, n in flat[key]["names"].items() if n},
            "keywords": keywords(node),
        })
    for loc_id in group_by_locality(SAMPLES):
        if loc_id.startswith("unknown"):
            continue
        loc = localities[loc_id]
        entries.append({
            "path": f"/localities/{loc_id}",
            "kind": "locality",
            "key": loc_id,
            "names": {lang: n for lang, n in loc["name"].items() if n},
            "keywords": keywords(loc) + [n for n in countries[loc["country"]]["name"].values() if n],
        })
    (SITE_ROOT / "jsondata/search_index.json").write_text(
        json.dumps({"entries": entries}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


def build_taxon_ancestors_map(taxonomy_info: Dict[str, TaxonDict]) -> Dict[str, List[str]]:
    """For each taxon key, return the full list of ancestor taxa including itself.

    Example: 'phacopida' -> ['animalia', 'arthropoda', 'trilobita', 'phacopida'].
    """
    result: Dict[str, List[str]] = {}

    def walk(taxon_key: str, taxon_info: TaxonDict, ancestors: List[str]) -> None:
        chain = ancestors + [taxon_key]
        result[taxon_key] = chain
        subtaxa = taxon_info.get("subtaxa") or {}
        for sub_key, sub_info in subtaxa.items():
            walk(sub_key, sub_info, chain)

    for top_key, top_info in taxonomy_info.items():
        walk(top_key, top_info, [])
    return result


def flat_taxa_list(taxonomy_info: Dict[str, TaxonDict]) -> List[Dict]:
    """Flat list of all taxa (excluding 'unclassified'), each with key, names, rank.

    Used to populate TAXA_INDEX for the explore page autocomplete.
    """
    result: List[Dict] = []

    def walk(taxon_key: str, taxon_info: TaxonDict) -> None:
        result.append({
            "key": taxon_key,
            "names": taxon_info["name"],
            "rank": taxon_info.get("rank"),
        })
        subtaxa = taxon_info.get("subtaxa") or {}
        for sub_key, sub_info in subtaxa.items():
            walk(sub_key, sub_info)

    for top_key, top_info in taxonomy_info.items():
        walk(top_key, top_info)
    return result


def compute_locality_taxa_present(
    samples: List[Sample], ancestors_map: Dict[str, List[str]]
) -> List[str]:
    """Union of all ancestor taxa for every sample at a locality.

    Returns a sorted list of taxon keys present at the locality, expanded to
    include all ancestors (so filtering by 'arthropoda' matches localities
    whose deepest sample is 'phacopida').
    """
    present: set[str] = set()
    for sample in samples:
        taxa = sample.lowest_taxa if isinstance(sample.lowest_taxa, list) else [sample.lowest_taxa]
        for taxon in taxa:
            if taxon is None:
                continue
            for ancestor in ancestors_map.get(taxon, [taxon]):
                present.add(ancestor)
    return sorted(present)


PHYLOPIC_CACHE_PATH = Path("jsondata/phylopic_cache.json")

# Taxa whose PhyloPic name differs from our key. The user-visible name stays
# the same; only the PhyloPic search query is overridden so the silhouette
# matches the colloquial meaning (e.g. "Plantae" = land plants, not algae).
PHYLOPIC_NAME_OVERRIDES = {
    "plantae": "Embryophyta",
    # "Proboscidea" the mammal order is a homonym of a myzostomid worm taxon on
    # PhyloPic, whose name filter returns the worm; query the elephant clade instead.
    "proboscidea": "Elephantimorpha",
}

# Own silhouettes for taxa PhyloPic lacks; these skip the PhyloPic lookup.
LOCAL_TAXON_ICONS = {
    "cuvierinidae": "/images/icons/cuvierina.svg",
    "cuvierina": "/images/icons/cuvierina.svg",
}


def _phylopic_get(path: str, params: Optional[Dict[str, str]] = None) -> Dict:
    """GET a PhyloPic API endpoint, following redirects."""
    url = f"https://api.phylopic.org{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


_LICENSE_NAMES = {
    "/licenses/by/": "CC BY",
    "/licenses/by-sa/": "CC BY-SA",
    "/licenses/by-nc/": "CC BY-NC",
    "/licenses/by-nc-sa/": "CC BY-NC-SA",
    "/licenses/by-nd/": "CC BY-ND",
    "/licenses/by-nc-nd/": "CC BY-NC-ND",
    "/publicdomain/zero/": "CC0",
    "/publicdomain/mark/": "Public Domain",
}


def _license_name_from_url(url: str) -> str:
    """Derive a short license label from a Creative Commons URL."""
    if not url:
        return ""
    for pattern, name in _LICENSE_NAMES.items():
        if pattern in url:
            version_match = re.search(r"/(\d+\.\d+)/?$", url)
            if version_match:
                return f"{name} {version_match.group(1)}"
            return name
    return url


def fetch_phylopic_attribution(image_uuid: str, build: str) -> Dict[str, str]:
    """Return {'artist', 'license_url', 'license_name'} for a PhyloPic image.

    Returns empty strings on failure rather than None — callers can treat
    them as missing without special-casing.
    """
    try:
        data = _phylopic_get(
            f"/images/{image_uuid}",
            {"build": build, "embed_contributor": "true"},
        )
        contributor = data.get("_embedded", {}).get("contributor", {})
        license_url = data.get("_links", {}).get("license", {}).get("href", "")
        return {
            "artist": contributor.get("name") or "Anonymous",
            "license_url": license_url,
            "license_name": _license_name_from_url(license_url),
        }
    except Exception as exc:
        LOGGER.warning(f"PhyloPic attribution fetch failed for {image_uuid}: {exc}")
        return {"artist": "", "license_url": "", "license_name": ""}


def fetch_phylopic_icon(taxon_name: str, build: str) -> Optional[Dict]:
    """Return {"vector_url", "image_uuid", "node_uuid", "artist", "license_*"} or None.

    Looks up the taxon node by name, then takes the first image filed under
    that exact node. Falls back to the first image of the node's clade if
    no node-specific image exists. Attribution data is fetched in the same pass.
    """
    def _list_images(params: Dict[str, str]) -> List[Dict]:
        """Call /images, returning [] on 404 (out-of-bounds page = no results)."""
        try:
            data = _phylopic_get("/images", params)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return []
            raise
        return data.get("_embedded", {}).get("items", [])

    try:
        nodes = _phylopic_get(
            "/nodes",
            {"build": build, "filter_name": taxon_name.lower(), "page": "0", "embed_items": "true"},
        )
        items = nodes.get("_embedded", {}).get("items", [])
        if not items:
            LOGGER.warning(f"PhyloPic: no node found for {taxon_name}")
            return None
        node_uuid = items[0]["uuid"]

        img_items = _list_images({
            "build": build, "filter_node": node_uuid, "page": "0", "embed_items": "true",
        })
        if not img_items:
            # Fall back to any image in the clade.
            img_items = _list_images({
                "build": build, "filter_clade": node_uuid, "page": "0", "embed_items": "true",
            })
        if not img_items:
            LOGGER.warning(f"PhyloPic: no images for {taxon_name}")
            return None
        img = img_items[0]
        attribution = fetch_phylopic_attribution(img["uuid"], build)
        return {
            "node_uuid": node_uuid,
            "image_uuid": img["uuid"],
            "vector_url": img.get("_links", {}).get("vectorFile", {}).get("href")
                or f"https://images.phylopic.org/images/{img['uuid']}/vector.svg",
            **attribution,
        }
    except Exception as exc:
        LOGGER.warning(f"PhyloPic fetch failed for {taxon_name}: {exc}")
        return None


def _get_phylopic_build() -> Optional[str]:
    """Fetch the current PhyloPic build number, or None on failure."""
    try:
        root = _phylopic_get("/")
        return str(root.get("build") or "") or None
    except Exception as exc:
        LOGGER.warning(f"PhyloPic root unreachable: {exc}")
        return None


def enrich_phylopic_cache() -> Dict[str, Dict]:
    """Backfill artist + license fields on existing cache entries.

    Reads `jsondata/phylopic_cache.json`, fetches attribution for entries
    missing the `artist` field, and writes the cache back. Returns the
    enriched cache dict.
    """
    cache_path = SITE_ROOT / PHYLOPIC_CACHE_PATH
    if not cache_path.exists():
        return {}
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    except Exception as exc:
        LOGGER.warning(f"PhyloPic cache unreadable: {exc}")
        return {}

    needs_attribution = [k for k, v in cache.items() if v.get("image_uuid") and not v.get("artist")]
    if not needs_attribution:
        return cache

    build = _get_phylopic_build()
    if not build:
        return cache

    for taxon in needs_attribution:
        attribution = fetch_phylopic_attribution(cache[taxon]["image_uuid"], build)
        if attribution["artist"]:
            cache[taxon].update(attribution)

    cache_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return cache


def get_phylopic_icons(taxa: List[str]) -> Dict[str, Dict]:
    """Return cached PhyloPic icon info for each taxon name (lowercased).

    Reads `jsondata/phylopic_cache.json`, fetches any missing taxa from the
    PhyloPic API, and writes the cache back. Missing taxa simply don't appear
    in the returned mapping (callers should fall back gracefully).
    """
    cache: Dict[str, Dict] = {}
    cache_path = SITE_ROOT / PHYLOPIC_CACHE_PATH
    if cache_path.exists():
        try:
            cache = json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception as exc:
            LOGGER.warning(f"PhyloPic cache unreadable, starting fresh: {exc}")
            cache = {}

    missing = [t for t in taxa if t not in cache]
    if not missing:
        return cache

    build = _get_phylopic_build()
    if not build:
        LOGGER.warning("PhyloPic build number missing; skipping fetch")
        return cache

    for taxon in missing:
        query_name = PHYLOPIC_NAME_OVERRIDES.get(taxon, taxon)
        info = fetch_phylopic_icon(query_name, build)
        if info:
            cache[taxon] = info

    cache_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return cache


# Cache the resolved {taxon_key: icon_url} mapping after the first computation
# so that multiple page generators can share it without re-fetching.
_TAXON_ICONS_RESOLVED: Optional[Dict[str, str]] = None


def get_resolved_taxon_icons() -> Dict[str, str]:
    """Return the per-taxon PhyloPic icon URLs with ancestor fallback.

    For taxa missing a direct PhyloPic silhouette, walks up the taxonomy
    until it finds an ancestor that does, so every entry in the result
    has *some* icon. The mapping is also written to `jsondata/taxa_icons.json`
    for client-side use (header search, etc.).
    """
    global _TAXON_ICONS_RESOLVED
    if _TAXON_ICONS_RESOLVED is not None:
        return _TAXON_ICONS_RESOLVED

    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    ancestors_map = build_taxon_ancestors_map(taxonomy_info)
    flat = flat_taxa_list(taxonomy_info)
    all_keys = [t["key"] for t in flat]

    phylopic_icons = get_phylopic_icons([k for k in all_keys if k not in LOCAL_TAXON_ICONS])
    direct = {k: v["vector_url"] for k, v in phylopic_icons.items() if v.get("vector_url")}
    direct.update(LOCAL_TAXON_ICONS)

    resolved: Dict[str, str] = {}
    for entry in flat:
        key = entry["key"]
        icon = direct.get(key)
        if not icon:
            for ancestor in reversed(ancestors_map.get(key, [])[:-1]):
                if ancestor in direct:
                    icon = direct[ancestor]
                    break
        if icon:
            resolved[key] = icon

    (SITE_ROOT / "jsondata/taxa_icons.json").write_text(
        json.dumps(resolved, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    _TAXON_ICONS_RESOLVED = resolved
    return resolved


def generate_explore_page():
    """Generate the Explore page (formerly map.html): filterable map + geological timeline."""
    with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
        geodata = json.load(f)
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    with open(SITE_ROOT / "jsondata/ics_periods.json", "r") as f:
        ics_periods = json.load(f)

    ancestors_map = build_taxon_ancestors_map(taxonomy_info)
    taxa_index = flat_taxa_list(taxonomy_info)
    samples_by_loc = group_by_locality(FOSSILS)

    # Major taxa shown as quick-select pills. Mostly phylum-level; dinosauria
    # is included as a sub-clade because it's a highlight of the collection.
    major_taxa = [
        "chordata", "dinosauria", "mollusca", "arthropoda", "echinodermata",
        "cnidaria", "plantae", "bacteria",
    ]

    # PhyloPic silhouettes for every taxon (with ancestor fallback). Shared via
    # the module-level cache so taxon-page generation can use the same data.
    taxon_icons = get_resolved_taxon_icons()
    for entry in taxa_index:
        entry["icon"] = taxon_icons.get(entry["key"])

    localities_dataset: List[Dict] = []
    for loc_id, loc_info in geodata["localities"].items():
        if "coords_lat" not in loc_info:
            continue
        samples = samples_by_loc.get(loc_id, [])
        # Choose a thumbnail from the first sample at this locality if available
        thumbnail = None
        if samples and samples[0].preview_images:
            first_img = samples[0].preview_images[0]
            thumbnail = f"{first_img['images_dir']}/thumbs_dir/{first_img['filename']}_thumb.jpg"
        localities_dataset.append({
            "key": loc_id,
            "name": loc_info["name"],
            "url": f"localities/{loc_id}",
            "coords": [float(loc_info["coords_lat"]), float(loc_info["coords_lon"])],
            "country": loc_info.get("country", "unknown"),
            "age": loc_info.get("age", {}),
            "sample_count": len(samples),
            "taxa_present": compute_locality_taxa_present(samples, ancestors_map),
            "thumbnail": thumbnail,
        })

    template_html = JINJA_ENV.get_template("map.html.template")
    map_html = template_html.render(
        **chrome_context("./"),
        meta_description="A fossil collection displayed on a filterable map and geological timeline.",
        localities_dataset=json.dumps(localities_dataset, ensure_ascii=False),
        taxa_index=json.dumps(taxa_index, ensure_ascii=False),
        major_taxa=json.dumps(major_taxa, ensure_ascii=False),
        ics_periods=json.dumps(ics_periods["periods"], ensure_ascii=False),
        countries=json.dumps(geodata["countries"], ensure_ascii=False),
        taxon_icons=json.dumps(taxon_icons, ensure_ascii=False),
    )
    # map.json kept for compatibility with the language-script dict path
    template_json = JINJA_ENV.get_template("map.json.template")
    write_app_page("map.html", map_html, Path("map.json"), template_json.render(languages=LANGUAGES))


# Kept as alias for backwards compatibility with any external callers.
generate_map_page = generate_explore_page

def group_by_taxon(samples: List[Sample]) -> Dict[str, List[Sample]]:
    taxon_dict: Dict[str, List[Sample]] = {}
    for sample in samples:
        taxa = sample.lowest_taxa if isinstance(sample.lowest_taxa, list) else [sample.lowest_taxa]
        for taxon in taxa:
            if taxon is None:
                taxon = "unclassified"
            if taxon not in taxon_dict:
                taxon_dict[taxon] = []
            taxon_dict[taxon].append(sample)
    return taxon_dict

def flatten_taxonomy_tree(path: Path, taxonomy: Dict[str, TaxonDict]) -> List[Tuple[str, TaxonDict]]:
    flat_taxonomy = []
    for taxon, taxon_info in taxonomy.items():
        taxon_info["path"] = (path / taxon / f"{taxon}.html").as_posix()
        flat_taxonomy.append((taxon, taxon_info))
        if "subtaxa" in taxon_info and taxon_info["subtaxa"]:
            flat_taxonomy.extend(flatten_taxonomy_tree(path / taxon, taxon_info["subtaxa"]))
    return flat_taxonomy

def generate_locality_pages():
    # Clean up old locality pages
    subprocess.run(["rm", "-rf", "localities"])
    os.mkdir("localities")
    # this method generates  /localities/<loc>.html pages with a page for each locality in geochronology.json
    samples_by_locality = group_by_locality(SAMPLES)
    with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
        geodata = json.load(f)
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = flatten_taxonomy_tree(Path("tree"), json.load(f))
    taxonomy_info.append(("unclassified", unknown_taxon_dict))
    taxonomy_info.sort()

    localities_info = geodata["localities"]

    for locality, samples in samples_by_locality.items():
        samples_by_taxon = group_by_taxon([s for s in samples if not s.modern])
        modern_by_taxon = group_by_taxon([s for s in samples if s.modern])
        locality_taxonomy_info = [(taxon_id, taxon_info) for taxon_id, taxon_info in taxonomy_info
                                  if taxon_id in samples_by_taxon or taxon_id in modern_by_taxon]

        html_file = Path(f"localities/{locality}.html")
        if not html_file.exists():
            html_file.touch()
        # The paleo-environment reconstruction is the page's hero band. Not every
        # locality has one — "unknown locality" is a bucket, not a place — and an
        # absent one must not be rendered as a 460px band of alt text.
        hero_image_path = SITE_ROOT / f"images/localities/thumbnails/{locality}.jpg"
        template_html = JINJA_ENV.get_template("locality.html.template")
        meta_keywords_combined = combine_meta_keywords(localities_info[locality].get("meta_keywords", {}))
        render_locality = lambda lang, _t=template_html, _l=locality: _t.render(
            **chrome_context(lang=lang, page_path=f"localities/{_l}.html"),
            samples_by_taxon=samples_by_taxon,
            modern_by_taxon=modern_by_taxon,
            locality_taxonomy_info=locality_taxonomy_info,
            dir="/localities",
            name_en=localities_info[locality]["name"]["en"],
            name_el=localities_info[locality]["name"]["el"],
            loc=localities_info[locality],
            loc_id=locality,
            has_hero_image=hero_image_path.exists(),
            page_period_color=ics_period_color(
                localities_info[locality].get("age", {}).get("period")),
            page_period_strip=period_strip(
                localities_info[locality].get("age", {}).get("period")),
            page_period_spine=period_strip(
                localities_info[locality].get("age", {}).get("period"), "to bottom"),
            age_span=deep_time_span([locality], lang),
            description_paragraphs=len(localities_info[locality]["description"]["en"]),
            meta_description=truncate_meta_description(localities_info[locality]["description"]["en"][0]),
            meta_keywords=meta_keywords_combined,
            page_url=absolute_url(f"localities/{locality}.html"),
            og_image=absolute_url(f"images/localities/thumbnails/{locality}.jpg"),
        )
        json_file = Path(f"localities/{locality}.json")
        if not json_file.exists():
            json_file.touch()
        template_json = JINJA_ENV.get_template("locality.json.template")
        locality_json = template_json.render(
            samples_by_taxon=samples_by_taxon,
            locality_taxonomy_info=locality_taxonomy_info,
            loc=localities_info[locality],
            to_grc_number=greek_numeral,
            globaldict=GLOBAL_DICT,
            languages=LANGUAGES,
            default_lang=DEFAULT_LANG,
            loc_id=locality,
            age_span=deep_time_span([locality]),
        )
        write_page(f"localities/{locality}.html", render_locality, json_file, locality_json)

class RecentlyUpdatedPage(NamedTuple):
    url: str
    lastmod: str
    title: Dict[str, str]
    thumbnail_jpg: str
    thumbnail_webp: str
    id: str
    description: Optional[Dict[str, str]] = None

def generate_locality_description(geochronology_info: Dict, locality_info: Dict, language: str) -> str:
    """
    Generates a short description for a locality based on its info.
    The format of the description is:
    "[country], [geological period]. [paleoecology highlights]"

    The full stop after the period separates the two clauses; the highlights carry
    whatever punctuation the data gives them, and nothing is appended to them here.

    :param geochronology_info: Taken from geochronology.json
    :type geochronology_info: Dict
    :param locality_info: The locality information taken from geochronology.json
    :type locality_info: Dict
    :param language: Language code ('el', 'en', 'grc')
    :type language: str
    :return: Generated description
    :rtype: str
    """
    country = geochronology_info["countries"].get(locality_info.get("country", {}), {}).get("name", {}).get(language, "")
    geological_period = period_name(locality_info.get("age"), language)
    paleoecology = locality_info.get("paleoecology_highlights", {}).get(language, "")

    setting = ", ".join(part for part in (country, geological_period) if part)
    return ". ".join(part for part in (setting, paleoecology) if part)

def get_journal_entry_title_description(journal_id: str) -> Tuple[Dict[str, str], Optional[Dict[str, str]]]:
    """
    Retrieves the title and description for a journal entry from its -<language>.md files.

    :param journal_id: Journal entry ID
    :type journal_id: str
    :return: Tuple of title dict and description dict
    :rtype: Tuple[Dict[str, str], Optional[Dict[str, str]]]
    """
    title: Dict[str, str] = {}
    description: Dict[str, str] = {}
    for lang in GLOBAL_DICT.keys():
        md_file = SITE_ROOT / "journal" / "entries" / f"{journal_id}-{lang.upper()}.md"
        if not md_file.exists():
            # Partial languages (e.g. cyp) are still being translated; a missing file
            # is expected, so don't warn — the entry just won't list that language.
            if not LANGUAGES.get(lang, {}).get("partial"):
                LOGGER.warning(f"Journal entry markdown file not found: {md_file}")
            continue
        entry = frontmatter.load(md_file)
        if "title" in entry.metadata:
            title[lang] = entry.metadata["title"]
        else:
            LOGGER.warning(f"Title not found in metadata of {md_file}")
        if "summary" in entry.metadata:
            description[lang] = entry.metadata["summary"]
        else: 
            LOGGER.warning(f"Summary not found in metadata of {md_file}")
    return title, description if description else None

def get_recently_updated_pages(n: int) -> List[RecentlyUpdatedPage]:
    """
    Uses sitemap.xml to get the n most recently updated pages.
    
    :param n: Number of pages to retrieve
    :type n: int
    :return: List of recently updated pages
    :rtype: List[Any]
    """
    sitemap_file = SITE_ROOT / "sitemap.xml"
    with open(sitemap_file, "r") as f:
        sitemap_xml = f.read()
    # Parse XML
    import xml.etree.ElementTree as ET
    root = ET.fromstring(sitemap_xml)
    namespace = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = []
    for url in root.findall("ns:url", namespace):
        loc = url.find("ns:loc", namespace).text or ""
        lastmod = url.find("ns:lastmod", namespace).text or ""

        relative_path = loc.replace(BASE_URL + "/", "")
        # The sitemap now lists every language variant of a page. "Recently updated"
        # wants one row per page, not one per language, and the row's own text is
        # already translated through the page dict, so only the canonical page counts.
        if is_language_variant(relative_path):
            continue
        # The sitemap lists addresses; the classification below keys off the file
        # each one is served from, and `url` stays the address for the link.
        file_path = doc_file(relative_path)
        basename = os.path.basename(file_path)
        description = None
        ignore = ["index.html", "gallery.html", "map.html", "acknowledgements.html", "quiz.html", "cookies.html"]
        if relative_path.startswith("localities"):
            # Locality page
            locality_id = os.path.splitext(basename)[0]
            with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
                geodata = json.load(f)
            locality_info = geodata["localities"].get(locality_id, {})
            title = locality_info.get("name", {})
            thumbnail_base = "images/localities/thumbnails"
            thumbnail_name = locality_id
            id = locality_id
            description = {
                language: generate_locality_description(geodata, locality_info, language) for language in title.keys()
            }
        elif relative_path.startswith("tree"):
            # Taxon page
            taxon_id = os.path.splitext(basename)[0]
            with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
                taxonomy_info = json.load(f)
            # Flatten taxonomy to find taxon info
            flat_taxonomy = flatten_taxonomy_tree(Path("tree"), taxonomy_info)
            taxon_info = dict(flat_taxonomy).get(taxon_id, {})
            # Only list languages that actually have a name yet; a partly-translated
            # taxon (e.g. English filled, others pending) leaves the rest empty.
            title = {language: name_translation.capitalize() for language, name_translation in taxon_info.get("name", {}).items() if name_translation}
            thumbnail_base = "images/thumbnails"
            thumbnail_name = taxon_info.get("name", {}).get("el", "").capitalize()
            id = taxon_id
            # A language's description may be missing or an empty list while it awaits
            # translation; fall back to an empty string rather than indexing into [].
            description = {
                language: (taxon_info.get("description", {}).get(language) or [""])[0] for language in title.keys()
            }
        elif file_path == "unclassified.html":
            title = {language: name_translation.capitalize() for language, name_translation in unknown_taxon_dict.get("name", {}).items()}
            thumbnail_base = "images/thumbnails/"
            thumbnail_name = "Αταξινόμητα"
            lastmod = lastmod
            id = "unclassified"
            description = {
                language: unknown_taxon_dict.get("description", {}).get(language, [""])[0] for language in title.keys()
            }
        elif relative_path.startswith("journal/"):
            # Journal entry page
            journal_id = os.path.splitext(basename)[0]
            if journal_id == "index":
                continue  # Skip journal index page
            title, description = get_journal_entry_title_description(journal_id)
            thumbnail_base = f"journal/media/{journal_id}/"
            thumbnail_name = "cover"
            id = journal_id
        elif file_path in ignore:
            LOGGER.debug(f"Skipping ignored page: {file_path}")
            continue
        else:
            LOGGER.warning(f"Skipping unknown relative path: {relative_path}")
            continue
        if all([loc, lastmod, title, id]):
          recentlyUpdatedPage = RecentlyUpdatedPage(
              url=relative_path,
              lastmod=lastmod,
              title=title,
              thumbnail_jpg = f"{thumbnail_base}/{thumbnail_name}.jpg",
              thumbnail_webp = f"{thumbnail_base}/webp_dir/{thumbnail_name}.webp",
              id=id,
              # The card is itself a link; a citation link inside it would break it open.
              description=description and {k: re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", v) for k, v in description.items()}
          )
          urls.append(recentlyUpdatedPage)
    
    # Sort by lastmod descending
    urls.sort(key=lambda x: datetime.fromisoformat(x.lastmod), reverse=True)
    return urls[:min(n, len(urls))]

GALLERY_REDIRECT_HTML = """\
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8" />
    <meta name="robots" content="noindex" />
    <link rel="canonical" href="{collection_url}" />
    <meta http-equiv="refresh" content="0; url=./collection#slideshow" />
    <script>location.replace('./collection' + location.search + '#slideshow');</script>
</head>
</html>
"""

def _num(value: float) -> str:
    """3.0 → "3", 11.7 → "11.7". Ages arrive as ints and floats interchangeably."""
    return f"{value:g}"


def split_age_quantity(from_ma: Optional[float], to_ma: Optional[float],
                       about_ma: Optional[float], lang: str) -> Tuple[str, str]:
    """An age range or estimate as (figure, unit): ("201–190", "million years ago").

    Below a million years, "0.129–0.0117 million years ago" is a bad way to say
    "129 to 11.7 thousand years ago": the reader is left counting decimal places
    to work out the scale. The unit is chosen from the oldest bound, so a range
    is never expressed in two units at once, and thousands are used rather than
    plain years so no thousands separator is needed — those differ by language
    and getting them wrong is worse than not having them.

    The two halves come back separately because the specimen cards set the figure
    large and the unit small under it; everywhere else they are joined by a space.
    """
    oldest = about_ma if about_ma is not None else from_ma
    if oldest is None:
        return "", ""
    thousands = oldest < 1.0
    unit = GLOBAL_DICT[lang].get("kya" if thousands else "mya", "")
    scale = 1000.0 if thousands else 1.0

    def q(v: float) -> str:
        return _num(round(v * scale, 3 if thousands else 6))

    if about_ma is not None:
        return f"~{q(about_ma)}", unit
    return f"{q(from_ma)}–{q(to_ma)}", unit


def format_age_quantity(from_ma: Optional[float], to_ma: Optional[float],
                        about_ma: Optional[float], lang: str) -> str:
    """The same quantity as one string: "201–190 million years ago"."""
    figure, unit = split_age_quantity(from_ma, to_ma, about_ma, lang)
    return f"{figure} {unit}" if figure else ""


def format_age(age: Dict, lang: str) -> str:
    """Just the quantity part of an age dict, for templates."""
    if not age:
        return ""
    return format_age_quantity(age.get("from"), age.get("to"), age.get("about"), lang)


def age_figure(age: Dict, lang: str) -> str:
    """The numbers alone — "201–190" — for the card's age strip."""
    if not age:
        return ""
    return split_age_quantity(age.get("from"), age.get("to"), age.get("about"), lang)[0]


def age_unit(age: Dict, lang: str) -> str:
    """The unit alone — "million years ago" — for the card's age strip."""
    if not age:
        return ""
    return split_age_quantity(age.get("from"), age.get("to"), age.get("about"), lang)[1]


def age_interval_name(age: Dict, lang: str) -> str:
    """The named interval alone: "Lower Jurassic", prefix included when there is one.

    Empty when the interval has no translation, which is how the caller knows to
    print the language's untranslated marker instead of a half-English label.
    """
    name = period_name(age, lang)
    if not name:
        return ""
    parts = []
    if age.get("prefix") and age["prefix"] in GLOBAL_DICT[lang]:
        parts.append(GLOBAL_DICT[lang][age["prefix"]].capitalize())
    parts.append(name)
    return " ".join(parts)


def period_name(age: Optional[Dict], lang: str) -> str:
    """The interval's name, "Pliocene–Pleistocene" for a span; empty if any part is untranslated."""
    periods = age_periods(age)
    if not periods or any(p not in GLOBAL_DICT[lang] for p in periods):
        return ""
    return "–".join(GLOBAL_DICT[lang][p].capitalize() for p in periods)


def _format_age_text(age: Dict, lang: str) -> str:
    """Format an age dict as '[Prefix] Period[, X-Y mya | ~X mya]'."""
    if not age:
        return ""
    parts = []
    if age.get("prefix") and age["prefix"] in GLOBAL_DICT[lang]:
        parts.append(GLOBAL_DICT[lang][age["prefix"]].capitalize())
    if period_name(age, lang):
        parts.append(period_name(age, lang))
    text = " ".join(parts)
    quantity = format_age(age, lang)
    if quantity:
        text += f", {quantity}"
    return text


# The same marks the per-page lightbox captions use (see the json templates),
# kept here as constants because this caption is built in Python rather than
# Jinja. Single-quoted so they can sit inside an HTML attribute.
_MARK_PIN = ("<svg class='meta-icon' viewBox='0 0 24 24' aria-hidden='true'>"
             "<path d='M12 21.5s7-6.1 7-11a7 7 0 1 0-14 0c0 4.9 7 11 7 11z'/>"
             "<circle cx='12' cy='10.2' r='2.6'/></svg>")
_MARK_TIME = ("<svg class='meta-icon' viewBox='0 0 24 24' aria-hidden='true'>"
              "<circle cx='12' cy='12' r='8.6'/><path d='M12 7.2V12l3.2 2'/></svg>")
_MARK_CART = ("<svg class='meta-icon' viewBox='0 0 24 24' aria-hidden='true'>"
              "<path d='M3.2 4.4h2.4l2.3 10.2h9.3l2.1-7.5H7'/>"
              "<circle cx='9.5' cy='19' r='1.4'/><circle cx='16.8' cy='19' r='1.4'/></svg>")
_MARK_LENS = ("<svg class='meta-icon' viewBox='0 0 24 24' aria-hidden='true'>"
              "<circle cx='10.5' cy='10.5' r='6'/><path d='M15 15l5.2 5.2'/></svg>")
# The usual "history" mark: a clock face inside a counter-clockwise arrow.
_MARK_HISTORY = ("<svg viewBox='0 0 24 24' aria-hidden='true'>"
                 "<path d='M3.6 12a8.4 8.4 0 1 0 2.5-6'/><path d='M3.4 4.6v4h4'/>"
                 "<path d='M12 7.8V12l2.8 1.8'/></svg>")


@functools.lru_cache(maxsize=1)
def identification_levels() -> Dict[str, Dict]:
    """Our verification scale; each level notes its HISPID equivalent."""
    with open(SITE_ROOT / "jsondata/identification_levels.json", "r") as f:
        return json.load(f)


def _level_label(ident: Dict, lang: str) -> str:
    level = identification_levels()[str(ident["identificationVerificationStatus"])]
    return level["label"].get(lang) or LANGUAGES[lang].get('marker', '')


def _identified_by(ident: Dict, lang: str) -> str:
    """Who identified it, and the year when known."""
    text = ident["identifiedBy"].get(lang) or LANGUAGES[lang].get('marker', '')
    if ident.get("dateIdentified"):
        text += f", {count_label(int(ident['dateIdentified'][:4]), lang)}"
    return text


def identification_text(sample: 'Sample', lang: str) -> Optional[str]:
    """The current identification as one line: how it was made, by whom, the year."""
    if not sample.identifications:
        return None
    ident = sample.identifications[-1]
    return f"{_level_label(ident, lang)}: {_identified_by(ident, lang)}"


def expert_identification(sample: 'Sample', lang: str) -> Optional[str]:
    """Template global: the badge label when an expert made the current identification."""
    if not sample.identifications:
        return None
    ident = sample.identifications[-1]
    return _level_label(ident, lang) if ident["identificationVerificationStatus"] >= 3 else None


def identification_row(sample: 'Sample', lang: str) -> str:
    """The current identification, opening onto the history when there is one.
    Shared by the lightbox and the collection sheet."""
    current = identification_text(sample, lang)
    history = sample.identifications
    if len(history) == 1 and not history[0].get("identificationRemarks"):
        return f"<span>{_MARK_LENS} {current}</span>"
    names = display_names(lang)
    marker = LANGUAGES[lang].get('marker', '')
    entries = []
    for n, ident in enumerate(history):
        state = "is-current" if n == len(history) - 1 else "is-past"
        # A compound specimen's taxon is a list, one per fossil, like lowest_taxa.
        taxa = ident["taxon"] if isinstance(ident["taxon"], list) else [ident["taxon"]]
        taxon_name = " · ".join(names[t].capitalize() if t in names else marker for t in taxa)
        year = (f"<span class='ident-year'>{count_label(int(ident['dateIdentified'][:4]), lang)}</span>"
                if ident.get("dateIdentified") else "")
        remark = (ident.get("identificationRemarks") or {}).get(lang)
        if remark:
            remark = linkify_citations(html_lib.escape(remark, quote=False), lang)
        entries.append(
            f"<li class='{state}'>{year}<span class='ident-taxon'>{taxon_name}</span>"
            f"<span class='ident-by'>{ident['identifiedBy'].get(lang) or marker}</span>"
            f"<span class='ident-level'>{_level_label(ident, lang)}</span>"
            + (f"<span class='ident-remark'>{remark}</span>" if remark else "")
            + "</li>"
        )
    label = GLOBAL_DICT[lang].get('identification-history') or marker
    # Only the history mark opens the timeline; the row itself is just the identification.
    toggle = ("var l=this.nextElementSibling;l.hidden=!l.hidden;"
              "this.setAttribute('aria-expanded',!l.hidden);"
              "this.parentNode.classList.toggle('is-open',!l.hidden)")
    return (f"<div class='ident-row'><span>{_MARK_LENS} {current}</span>"
            f"<button type='button' class='ident-toggle' title='{label}' aria-label='{label}' "
            f"aria-expanded='false' onclick=\"{toggle}\">{_MARK_HISTORY}</button>"
            f"<ol class='ident-history' hidden>{''.join(entries)}</ol></div>")


def _build_lightbox_caption(image: Dict, sample: 'Sample', locality_info: Optional[Dict],
                            taxonomy_paths: Dict[str, str], lang: str,
                            heading: Optional[str], taxon_links: bool,
                            section_taxon: Optional[Dict]) -> str:
    """The data-sub-html markup for one lightbox image.

    `heading` is the "Specimen 3" line, or None on the gallery page. `taxon_links`
    lists the sample's taxa; `section_taxon` names only the one whose section the
    photograph sits in, as a locality page does.
    """
    caption = image['caption'].get(lang) or LANGUAGES[lang].get('marker', '')
    parts = [f"<h2>{heading}</h2>"] if heading else []
    if caption:
        parts.append(f"<p>{caption}</p>")
    # One line per kind: where and when, what, who identified it, provenance.
    meta_lines: List[str] = []
    meta_rows: List[str] = []
    # Links out of a caption must land in the language being read. These are data
    # rather than script, so check_page_links never saw them and they pointed at
    # English from every language.
    mirror = "" if lang == DEFAULT_LANG else f"{lang}/"
    if locality_info:
        loc_name = locality_info.get("name", {}).get(lang) or LANGUAGES[lang].get('marker', '')
        loc_id = sample.locality
        if loc_name and loc_id:
            meta_rows.append(
                f"<span>{_MARK_PIN} <a href='/{mirror}localities/{loc_id}'>"
                f"{loc_name}</a></span>"
            )
        # A modern shell does not share the locality's age.
        age_text = None if sample.modern else _format_age_text(locality_info.get("age", {}), lang)
        if age_text:
            meta_rows.append(f"<span>{_MARK_TIME} {age_text}</span>")
    if sample.modern:
        meta_rows.append(f"<span>{_MARK_TIME} {ui_string('modern-specimen', lang)}</span>")
    if meta_rows:
        meta_lines.append("".join(meta_rows))
        meta_rows = []
    if section_taxon:
        section_name = section_taxon["name"].get(lang) or LANGUAGES[lang].get('marker', '')
        dagger = "†" if section_taxon.get("extinct") else ""
        meta_rows.append(
            f"<span><a href='/{mirror}{doc_url(str(section_taxon['path']))}'>"
            f"{dagger}{section_name.capitalize()}</a></span>"
        )
    if taxon_links:
        taxa = sample.lowest_taxa if isinstance(sample.lowest_taxa, list) else [sample.lowest_taxa]
        names = display_names(lang)
        for t in taxa:
            if t and t in names and t in taxonomy_paths:
                meta_rows.append(
                    # No mark: a taxon name is a taxon name. The shell that was
                    # here read as neither a shell nor a specimen.
                    f"<span><a href='/{mirror}{doc_url(taxonomy_paths[t])}'>"
                    f"{names[t].capitalize()}</a></span>"
                )
    if meta_rows:
        meta_lines.append("".join(meta_rows))
    if sample.identifications:
        meta_lines.append(identification_row(sample, lang))
    if sample.acquisition == 'purchased':
        purchased_label = GLOBAL_DICT[lang].get('acquisition-purchased') or LANGUAGES[lang].get('marker', '')
        line = f"<span>{_MARK_CART} {purchased_label}</span>"
        detail = (sample.acquisition_details or {}).get(lang) or LANGUAGES[lang].get('marker', '')
        if detail:
            line += f"<span class='lightbox-acquisition-detail'>{detail}</span>"
        meta_lines.append(line)
    if meta_lines:
        parts.append("<div class='lightbox-meta'>"
                     + "".join(f"<div class='meta-line'>{line}</div>" for line in meta_lines)
                     + "</div>")
    # This goes into a double-quoted attribute; the markup above uses single quotes,
    # so the only double quote left to escape is one a caption was written with.
    return "".join(parts).replace('"', "&quot;")


def lightbox_caption(image: Dict, sample: 'Sample', lang: str, number: int,
                     taxon: Optional[Dict]) -> str:
    """Template global: the caption for image `number` on a taxon (taxon=None) or
    locality page. A taxon page names the locality, a locality page the taxon."""
    cfg = LANGUAGES[lang]
    counted = greek_numeral(number) if cfg["grc_numbers"] else number
    return _build_lightbox_caption(
        image,
        sample,
        None if taxon else get_localities_info().get(sample.locality),
        {},
        lang,
        heading=f'{cfg["sample_word"]} {counted}',
        taxon_links=False,
        section_taxon=taxon,
    )


JINJA_ENV.globals["lightbox_caption"] = lightbox_caption
JINJA_ENV.globals["expert_identification"] = expert_identification


def generate_gallery_redirect():
    """The gallery became the collection's slideshow; /gallery forwards old links there."""
    (SITE_ROOT / "gallery.html").write_text(
        GALLERY_REDIRECT_HTML.format(collection_url=absolute_url(doc_url("collection.html"))))

def _count_taxa(taxonomy_info: Dict) -> int:
    """Recursively count every taxon node in the taxonomy tree."""
    n = 0
    for info in taxonomy_info.values():
        n += 1
        subtaxa = info.get("subtaxa") or {}
        if subtaxa:
            n += _count_taxa(subtaxa)
    return n


def _image_add_dates() -> Dict[str, str]:
    """When each file under images/ first entered the repository.

    A sample carries no date of its own — samples_info.json records what a
    specimen is, not when it was catalogued — so the date comes from the history
    of its photographs. One `git log` pass over the whole directory is enough;
    walking per sample would be 333 subprocesses. Later commits are listed
    first, so a path seen again is an earlier add and overwrites the entry,
    leaving the date the file was actually introduced.

    Returns an empty mapping when there is no usable history (a shallow clone, a
    source tarball), and the caller drops the section rather than inventing an
    order.
    """
    try:
        out = subprocess.run(
            ["git", "-c", "core.quotepath=false", "log", "--diff-filter=A",
             "--name-only", "--format=%x00%aI", "--", "images/"],
            cwd=SITE_ROOT, capture_output=True, text=True, timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return {}
    if out.returncode != 0:
        return {}

    dates: Dict[str, str] = {}
    current = ""
    for line in out.stdout.splitlines():
        if line.startswith("\0"):
            current = line[1:].strip()
        elif line.strip() and current:
            dates[line.strip()] = current
    return dates


@functools.lru_cache(maxsize=1)
def _taxon_page_links() -> Dict[str, Dict]:
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    links: Dict[str, Dict] = {}
    for taxon, taxon_dict in taxonomy_info.items():
        links.update(generate_taxa_info(SITE_ROOT / "tree", taxon, taxon_dict))
    return links


def sample_page(sample: Sample) -> str:
    """The page a specimen lives on: its taxon's, or the unclassified page.

    Deep-linked by #sample-<id>, which share.js already knows how to open and highlight.
    """
    taxon = sample.lowest_taxa
    if isinstance(taxon, list):
        taxon = next((t for t in taxon if t), None)
    page = _taxon_page_links().get(taxon, {}).get("link") if taxon else None
    return page or "unclassified"


def dated_samples() -> List[Tuple[str, Sample]]:
    """(date added, sample) for every specimen with photographs in git history.

    A specimen's date is the earliest add date among its photographs, so
    re-processing thumbnails years later does not make an old find look new.
    """
    add_dates = _image_add_dates()
    dated = []
    for sample in SAMPLES:
        stamps = [add_dates[p] for p in
                  (f"{img['images_dir']}/{img['filename']}.jpg" for img in sample.preview_images)
                  if p in add_dates]
        if stamps:
            dated.append((min(stamps), sample))
    return dated


def get_recently_catalogued_samples(n: int) -> List[Dict]:
    """The n most recently added specimens, newest first."""
    dated = dated_samples()
    dated.sort(key=lambda pair: pair[0], reverse=True)

    catalogued = []
    for _, sample in dated[:n]:
        images = sample.preview_images
        catalogued.append({
            "sample_id": sample.sample_id,
            "href": sample_page(sample),
            "images_dir": images[0]["images_dir"],
            "filename": images[0]["filename"],
            "alt_filename": images[1]["filename"] if len(images) > 1 else None,
            "n_images": len(sample.display_images),
        })
    return catalogued


# ── The homepage mosaic ────────────────────────────────────────────────────────
# Enough cells to fill the band on a wide window; the rest of the time the surplus
# is clipped (see #hero-grid in style.css).
MOSAIC_CELLS = 130
# Three filled cells in every ten. Drawing them at random over the whole grid
# instead would let a phone, which sees only the first sixteen, come up nearly
# empty; stratifying keeps every prefix filled at the same rate.
MOSAIC_BLOCK = 10
MOSAIC_FILLED = 3
MOSAIC_TINTS = 6  # .m-t1 … .m-t6


def build_mosaic_groups() -> List[dict]:
    """Every thumbnail the mosaic can draw, grouped so one specimen cannot appear twice.

    A group is {"href": page, "dirs": [[images_dir, [filename, ...]], ...]}; the browser
    assembles "<images_dir>/thumbs_dir/<filename>_thumb.webp". Batch items share their
    batch's group, whose own photographs show all of them at once, and its first item's page.
    """
    groups: Dict[str, Dict[str, List[str]]] = {}
    hrefs: Dict[str, str] = {}
    for sample in SAMPLES:
        key = mosaic_group_key(sample)
        hrefs.setdefault(key, f"{sample_page(sample)}#sample-{sample.sample_id}")
        for image in sample.preview_images:
            groups.setdefault(key, {}).setdefault(image["images_dir"], []).append(image["filename"])
    return [{"href": hrefs[key], "dirs": [[d, names] for d, names in dirs.items()]}
            for key, dirs in groups.items() if dirs]


def mosaic_group_key(sample: Sample) -> str:
    return str(sample.batch_images_dir) if sample.batch_images_dir else sample.sample_id


def build_collection_details() -> dict:
    """What the collection's card says about each mosaic group, index for index.

    Grouped by the same walk over SAMPLES as build_mosaic_groups, so the order matches.
    Kept out of mosaic.json, which the homepage band loads on every visit; this is
    fetched only once the collection opens. Taxa are dict keys the browser names in
    the reader's language; a derived locality's age is narrowed by what the specimens
    are, as on the locality pages.
    """
    localities = get_localities_info()
    members: Dict[str, List[Sample]] = {}
    for sample in SAMPLES:
        members.setdefault(mosaic_group_key(sample), []).append(sample)

    details = []
    used = set()
    named = set()
    for samples in members.values():
        if not any(s.preview_images for s in samples):
            continue
        taxa = []
        for sample in samples:
            low = sample.lowest_taxa if isinstance(sample.lowest_taxa, list) else [sample.lowest_taxa]
            taxa += [t for t in low if t and t not in taxa]
        loc_id = next((s.locality for s in samples if s.locality), None)
        age = None
        if loc_id:
            used.add(loc_id)
            age = dict(localities[loc_id].get("age") or {}) or None
            narrowed = derived_locality_ages({loc_id: samples}).get(loc_id)
            if narrowed:
                age = {"from": narrowed[0], "to": narrowed[1]}
        named.update(taxa)
        modern = all(s.modern for s in samples)
        details.append({"taxa": taxa, "locality": loc_id, "age": None if modern else age,
                        "modern": modern})

    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        names_el = {t["key"]: t["names"]["el"] for t in flat_taxa_list(json.load(f))}
    icons = get_resolved_taxon_icons()

    def art(taxon: str) -> Optional[str]:
        # The illustration heading the taxon's page, where there is one.
        path = f"images/thumbnails/webp_dir/{names_el[taxon].capitalize()}.webp"
        return path if (SITE_ROOT / path).is_file() else None

    return {
        "groups": details,
        "taxa": {t: {"href": _taxon_page_links()[t]["link"], "art": art(t), "icon": icons.get(t)}
                 for t in named},
        "localities": {loc_id: {"name": localities[loc_id]["name"], "href": f"localities/{loc_id}"}
                       for loc_id in used},
    }


def mosaic_first_frame(groups: List[dict]) -> List[dict]:
    """The mosaic as the page first paints it.

    Decided here rather than in the browser: a band that assembles itself once a
    script has run is the blank-then-pop this site took out of every other page.
    """
    blocks = MOSAIC_CELLS // MOSAIC_BLOCK
    # Sampled once across the whole frame, so no specimen is in two cells at a time.
    chosen = random.sample(range(len(groups)), k=blocks * MOSAIC_FILLED)
    cells = []
    for _ in range(blocks):
        filled = set(random.sample(range(MOSAIC_BLOCK), k=MOSAIC_FILLED))
        for slot in range(MOSAIC_BLOCK):
            photo = None
            if slot in filled:
                photos = [f"{d}/thumbs_dir/{name}_thumb.webp"
                          for d, names in groups[chosen.pop()]["dirs"] for name in names]
                photo = random.choice(photos)
            cells.append({"photo": photo, "tint": random.randrange(1, MOSAIC_TINTS + 1)})
    return cells


def generate_index_html():
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
        geodata = json.load(f)

    # Stats for the homepage counters panel. Localities are counted only if
    # they have real coordinates (skips placeholders like "unknown-cyprus").
    localities = geodata["localities"]
    n_localities = sum(1 for loc in localities.values() if "coords_lat" in loc)
    n_taxa = _count_taxa(taxonomy_info)
    n_samples = len(SAMPLES)
    n_countries = len({loc["country"] for loc in localities.values()
                       if "coords_lat" in loc and loc.get("country")})

    template_html = JINJA_ENV.get_template("index.html.template")
    # Four updated pages and eight new specimens: the specimens are the reason to
    # come back, the page list is the footnote saying what else moved.
    recent_updates = get_recently_updated_pages(4)
    recently_catalogued = get_recently_catalogued_samples(8)

    mosaic_groups = build_mosaic_groups()
    (SITE_ROOT / "jsondata/mosaic.json").write_text(
        json.dumps(mosaic_groups, ensure_ascii=False, separators=(",", ":"))
    )
    (SITE_ROOT / "jsondata/collection.json").write_text(
        json.dumps(build_collection_details(), ensure_ascii=False, separators=(",", ":"))
    )
    # One frame for all four languages: the photographs are the same page in any of
    # them, and building it once keeps the four documents byte-comparable.
    mosaic_cells = mosaic_first_frame(mosaic_groups)

    render_index = lambda lang: template_html.render(
        **chrome_context(lang=lang, page_path="index.html"),
        taxonomy=taxonomy_info,
        recent_updates=recent_updates,
        recently_catalogued=recently_catalogued,
        n_localities=n_localities,
        n_taxa=n_taxa,
        n_samples=n_samples,
        n_countries=n_countries,
        mosaic_cells=mosaic_cells,
        page_url=BASE_URL + "/",
        og_image=absolute_url("images/icons/gallery.jpg"),
    )

    template_json = JINJA_ENV.get_template("index.json.template")
    index_json = template_json.render(
        taxonomy=taxonomy_info,
        recent_updates=recent_updates,
        languages=LANGUAGES,
    )
    write_page("index.html", render_index, SITE_ROOT / "index.json", index_json)


# The collection page: one tile per specimen, arranged by the browser
# (scripts/field.js) by taxonomy or by time.
FIELD_TILE = 72  # px of one specimen in the atlas


def _field_age(loc_id: Optional[str], samples: List[Sample]) -> Optional[List[float]]:
    """A specimen's age as [older, younger] in Ma, from its locality."""
    if not loc_id:
        return None
    localities = get_localities_info()
    narrowed = derived_locality_ages({loc_id: samples}).get(loc_id)
    if narrowed:
        return [float(narrowed[0]), float(narrowed[1])]
    age = localities[loc_id].get("age") or {}
    if age.get("from") is not None and age.get("to") is not None:
        return [float(age["from"]), float(age["to"])]
    if age.get("about") is not None:
        return [float(age["about"]), float(age["about"])]
    band = next((b for b in ics_bands() if b["key"] == age.get("period")), None)
    return [float(band["from"]), float(band["to"])] if band else None


def build_field() -> List[dict]:
    """Every specimen as a tile, plus what the browser needs to arrange and describe it.

    Writes jsondata/field.json and images/field/atlas.webp: one square crop per tile,
    so the whole field paints from a single image when zoomed out. Returns the tiles
    for the template, which prerenders them as links.
    """
    from PIL import Image

    members: Dict[str, List[Sample]] = {}
    for sample in SAMPLES:
        if sample.preview_images:
            members.setdefault(mosaic_group_key(sample), []).append(sample)

    recent = {s["sample_id"] for s in get_recently_catalogued_samples(8)}
    localities = get_localities_info()
    ancestors = get_taxon_ancestors()
    links = _taxon_page_links()
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    names = {t["key"]: t["names"] for t in flat_taxa_list(taxonomy_info)}
    extinct: Dict[str, bool] = {}

    def walk(key: str, info: Dict) -> None:
        extinct[key] = bool(info.get("extinct"))
        for sub_key, sub_info in (info.get("subtaxa") or {}).items():
            walk(sub_key, sub_info)
    for key, info in taxonomy_info.items():
        walk(key, info)

    groups = list(members.values())
    cols = max(1, int(len(groups) ** 0.5 + 0.999))
    rows = (len(groups) + cols - 1) // cols
    atlas = Image.new("RGB", (cols * FIELD_TILE, rows * FIELD_TILE), (22, 20, 17))

    items, used_taxa, used_locs = [], set(), set()
    for index, samples in enumerate(groups):
        first = samples[0]
        taxa: List[str] = []
        for sample in samples:
            low = sample.lowest_taxa if isinstance(sample.lowest_taxa, list) else [sample.lowest_taxa]
            taxa += [t for t in low if t and t not in taxa]
        loc_id = next((s.locality for s in samples if s.locality), None)
        # All views, including batch context, without repeating a shared photograph.
        photos = list({(img["images_dir"], img["filename"]): img
                       for s in samples for img in s.display_images}.values())

        src = SITE_ROOT / photos[0]["images_dir"] / "thumbs_dir" / f"{photos[0]['filename']}_thumb.jpg"
        color = "#2a2620"
        if src.is_file():
            with Image.open(src) as im:
                im = im.convert("RGB")
                side = min(im.size)
                left, top = (im.width - side) // 2, (im.height - side) // 2
                crop = im.crop((left, top, left + side, top + side)).resize((FIELD_TILE, FIELD_TILE), Image.LANCZOS)
                atlas.paste(crop, ((index % cols) * FIELD_TILE, (index // cols) * FIELD_TILE))
                r, g, b = crop.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
                color = f"#{r:02x}{g:02x}{b:02x}"

        for taxon in taxa:
            used_taxa.update(ancestors.get(taxon, [taxon]))
        if loc_id:
            used_locs.add(loc_id)
        items.append({
            "id": first.sample_id,
            "h": f"{sample_page(first)}#sample-{first.sample_id}",
            "t": taxa,
            "l": loc_id,
            "a": _field_age(loc_id, samples),
            "c": color,
            "p": [[img["images_dir"], img["filename"]] for img in photos],
            "_captions": [img.get("caption") or {} for img in photos],
            "n": 1 if any(s.sample_id in recent for s in samples) else 0,
            "b": 1 if any(s.acquisition == "purchased" for s in samples) else 0,
        })
        identified = next((s for s in samples if s.identifications), None)
        if identified:
            items[-1]["i"] = {lang: identification_row(identified, lang) for lang in LANGUAGE_CODES}

    out_dir = SITE_ROOT / "images/field"
    out_dir.mkdir(parents=True, exist_ok=True)
    atlas.save(out_dir / "atlas.webp", "WEBP", quality=74, method=6)

    taxa_table = {}
    icons = get_resolved_taxon_icons()
    for key in used_taxa:
        link = links.get(key, {}).get("link")
        taxa_table[key] = {
            "path": link.split("/")[1:-1] if link else [key],
            "h": link,
            "x": extinct.get(key, False),
            "i": icons.get(key),   # PhyloPic silhouette, the fallback for a node's mark
        }
        # The taxon's painted plate, which the tree's nodes show: easier to read than a silhouette.
        plate = f"images/thumbnails/thumbs_dir/{names[key]['el'].capitalize()}_thumb.webp" if key in names else None
        if plate and (SITE_ROOT / plate).exists():
            taxa_table[key]["pl"] = plate
    loc_table = {}
    for loc_id in used_locs:
        loc = localities[loc_id]
        loc_table[loc_id] = {
            "name": loc["name"],
            "h": f"localities/{loc_id}",
            "lat": loc.get("coords_lat"),
            "lon": loc.get("coords_lon"),
            "cc": loc.get("country"),
            "flag": country_to_flag_emoji(loc["country"]) if loc.get("country") else "",
            "c": ics_period_color((loc.get("age") or {}).get("period")),
        }
    # Captions are fetched only once a specimen is opened, so they live apart.
    captions = [item.pop("_captions") for item in items]
    (SITE_ROOT / "jsondata/field-captions.json").write_text(
        json.dumps(captions, ensure_ascii=False, separators=(",", ":"))
    )
    with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
        countries = json.load(f)["countries"]
    bands = [{"key": b["key"], "from": b["from"], "to": b["to"], "c": b["color"],
              "ink": label_ink(b.get("color"))} for b in ics_bands()]
    data = {
        "tile": FIELD_TILE, "cols": cols, "rows": rows,
        "atlas": f"images/field/atlas.webp?v={hashlib.sha256((out_dir / 'atlas.webp').read_bytes()).hexdigest()[:8]}",
        "items": items, "taxa": taxa_table, "localities": loc_table, "bands": bands,
        # Country names for the place filter, only the countries the collection is from.
        "countries": {cc: c["name"] for cc, c in countries.items()
                      if any(l["cc"] == cc for l in loc_table.values())},
    }
    (SITE_ROOT / "jsondata/field.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    )

    # For the template: each tile's place in the atlas and its label in every language.
    tiles = []
    for index, item in enumerate(items):
        label = {}
        for lang in LANGUAGES:
            parts = [(names.get(t, {}).get(lang) or names.get(t, {}).get("en") or t).capitalize() for t in item["t"]]
            taxon_text = ", ".join(parts) or ui_string("unclassified", lang)
            place = (localities.get(item["l"], {}).get("name", {}).get(lang) or "") if item["l"] else ""
            label[lang] = f"{taxon_text} · {place}" if place else taxon_text
        tiles.append({**item, "col": index % cols, "row": index // cols, "label": label})
    return tiles


def generate_collection_html():
    """Generate /collection.html — every specimen on one canvas, by taxonomy or by time."""
    field_tiles = build_field()
    with open(SITE_ROOT / "jsondata/field.json", "r") as f:
        field_meta = json.load(f)
    template_html = JINJA_ENV.get_template("collection.html.template")
    template_json = JINJA_ENV.get_template("collection.json.template")
    write_app_page(
        "collection.html",
        template_html.render(
            **chrome_context(),
            field_tiles=field_tiles,
            field_cols=field_meta["cols"],
            field_rows=field_meta["rows"],
            field_atlas=field_meta["atlas"],
            n_samples=len(SAMPLES),
        ),
        SITE_ROOT / "collection.json",
        template_json.render(languages=LANGUAGES),
    )


def generate_quiz_bank_json():
    """Merge jsondata/quiz/{taxa,localities}/*.json into one file for the quiz page."""
    bank = {
        kind: {p.stem: json.loads(p.read_text(encoding="utf-8"))["questions"]
               for p in sorted((SITE_ROOT / "jsondata/quiz" / kind).glob("*.json"))}
        for kind in ("taxa", "localities")
    }
    (SITE_ROOT / "jsondata/quiz_bank.json").write_text(
        json.dumps(bank, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def generate_quiz_html():
    """Generate /quiz.html — interactive taxonomy quiz. All logic runs client-side."""
    generate_quiz_bank_json()
    template_html = JINJA_ENV.get_template("quiz.html.template")
    template_json = JINJA_ENV.get_template("quiz.json.template")
    write_app_page(
        "quiz.html",
        template_html.render(**chrome_context()),
        SITE_ROOT / "quiz.json",
        template_json.render(languages=LANGUAGES),
    )


def generate_cookies_html():
    """Generate /cookies.html — transparency page for cookies and localStorage."""
    template_html = JINJA_ENV.get_template("cookies.html.template")
    template_json = JINJA_ENV.get_template("cookies.json.template")
    write_page(
        "cookies.html",
        lambda lang: template_html.render(**chrome_context(lang=lang, page_path="cookies.html")),
        SITE_ROOT / "cookies.json",
        template_json.render(languages=LANGUAGES),
    )


def generate_404_html():
    """Generate /404.html — what Cloudflare Pages serves for an address with no file.

    With no 404.html in the deployed tree, Pages answers an unmatched address with
    index.html and a 200: a dead link returns the homepage, its relative asset paths
    resolved against whatever depth was asked for, and a crawler is told the address
    exists. Pages serves the 404.html nearest the requested path, so each language
    mirror gets its own and /el/... fails in Greek.

    Every link here is root-absolute, because the page is served at an address it
    cannot know the depth of — the same reason the chrome fallbacks in
    generate_chrome_fallback_files() are.
    """
    template_html = JINJA_ENV.get_template("404.html.template")
    template_json = JINJA_ENV.get_template("404.json.template")

    def render(lang: str) -> str:
        context = chrome_context("/", lang=lang)
        # Assets are shared, but page links stay in the mirror the reader failed in.
        context["page_prefix"] = "/" + lang_dir(lang)
        # The template declares noindex for every language, not just the partial ones,
        # so head_lang.html must not declare it a second time.
        context["page_noindex"] = False
        return template_html.render(**context)

    write_page(
        "404.html",
        render,
        SITE_ROOT / "404.json",
        template_json.render(languages=LANGUAGES),
    )


def generate_acknowledgements_html():
    """Generate /acknowledgements.html — credits for PhyloPic, AI, fonts, libraries."""
    cache = enrich_phylopic_cache()

    # The cache accumulates every taxon ever fetched, including ones later removed from
    # the taxonomy. Only credit (and emit a translation key for) taxa that still exist,
    # otherwise a removed taxon like `myliobatidae` lingers here and its untranslatable
    # key logs "Missing translation for ..." on the page.
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    valid_taxon_keys = {t["key"] for t in flat_taxa_list(taxonomy_info)}

    attributions = []
    for taxon_key, entry in cache.items():
        if taxon_key not in valid_taxon_keys or taxon_key in LOCAL_TAXON_ICONS:
            continue
        if not entry.get("image_uuid") or not entry.get("artist"):
            continue
        attributions.append({
            "taxon_key": taxon_key,
            "taxon_name": taxon_key.replace("_", " ").title(),
            "image_uuid": entry["image_uuid"],
            "vector_url": entry["vector_url"],
            "artist": entry["artist"],
            "license_name": entry.get("license_name", ""),
            "license_url": entry.get("license_url", ""),
        })
    attributions.sort(key=lambda a: a["taxon_name"])

    template_html = JINJA_ENV.get_template("acknowledgements.html.template")
    template_json = JINJA_ENV.get_template("acknowledgements.json.template")
    write_page(
        "acknowledgements.html",
        lambda lang: template_html.render(
            **chrome_context(lang=lang, page_path="acknowledgements.html"),
            phylopic_attributions=attributions,
        ),
        SITE_ROOT / "acknowledgements.json",
        template_json.render(languages=LANGUAGES),
    )


def generate_feeds():
    """Atom feeds of new taxa, localities, specimens and journal entries.

    Must run after every page is written: an item is left out of a language's
    feed while its page there still shows the untranslated marker.
    """
    from PIL import Image as PILImage

    items: List[FeedItem] = []
    names = {lang: build_taxa_names()[lang] for lang in LANGUAGE_CODES}
    icons = get_resolved_taxon_icons()
    taxon_links = _taxon_page_links()
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxa = dict(flatten_taxonomy_tree(Path("tree"), json.load(f)))
    with open(SITE_ROOT / "jsondata/geochronology.json", "r") as f:
        geodata = json.load(f)
    samples_by_locality = group_by_locality(SAMPLES)

    def text(s: str, lang: str) -> str:
        return linkify_citations(html_lib.escape(s), lang, BASE_URL + "/")

    def paragraphs(texts: List[str], lang: str) -> str:
        return "".join(f"<p>{text(t, lang)}</p>" for t in texts if t)

    def image(path: str, href: Optional[str] = None) -> str:
        """A full-width picture in its own paragraph; `href` should be a page."""
        if not (SITE_ROOT / path).exists():
            return ""
        img = f'<img src="{site_url(path)}" alt="">'
        return f'<p><a href="{href}">{img}</a></p>' if href else f"<p>{img}</p>"

    def sized(src: str, width: int, height: int) -> str:
        # Readers' own stylesheets (Liferea: max-width 100%, height auto) override
        # bare attributes, so the size is also set inline.
        return (f'<img src="{src}" alt="" width="{width}" height="{height}" '
                f'style="width: {width}px; height: {height}px; display: inline-block; '
                f'vertical-align: middle">')

    def small(path: str, height: int) -> str:
        """A local image scaled to `height`, keeping its aspect."""
        if not (SITE_ROOT / path).exists():
            return ""
        with PILImage.open(SITE_ROOT / path) as im:
            w, h = im.size
        return sized(site_url(path), round(w * height / h), height)

    def link(page: str, lang: str, label: str, fragment: str = "") -> str:
        return f'<a href="{page_url(page, lang, fragment)}">{html_lib.escape(label)}</a>'

    def teaser(paragraph: str, page: str, lang: str) -> str:
        """The first half of a paragraph, cut mid-sentence, and a link to the rest."""
        plain = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", paragraph)
        words = re.sub(r"<[^>]+>|\*", "", plain).split()
        cut = max(1, len(words) // 2)
        # Never stop on a full stop: the point is a sentence left hanging.
        while cut < len(words) - 1 and words[cut - 1][-1] in ".;:!·":
            cut += 1
        return (f"<p>{html_lib.escape(' '.join(words[:cut]))}… "
                f"{link(page, lang, GLOBAL_DICT[lang]['read-more'])}</p>")

    def thumb_row(thumbs: List[Tuple[str, str]], height: int = 80) -> str:
        """Small images side by side, each a link: (site path, href) pairs."""
        cells = [f'<a href="{href}">{small(path, height)}</a>'
                 for path, href in thumbs if (SITE_ROOT / path).exists()]
        return f"<p>{' '.join(cells)}</p>" if cells else ""

    def taxon_title(key: str, lang: str) -> str:
        """As the taxon page heads itself: "†Name (†Latin)"."""
        dagger = "†" if taxa[key].get("extinct") else ""
        title = f"{dagger}{names[lang][key]}"
        if LANGUAGES[lang]["append_en_name"]:
            title += f" ({dagger}{names[DEFAULT_LANG][key]})"
        return title

    def known_range(age: Dict, lang: str) -> str:
        """ "Known range: 66–0 million years ago", with 0 said as "today"."""
        figure, unit = split_age_quantity(age["from"], age["to"], None, lang)
        if age["to"] == 0:
            span = f"{figure.split('–')[0]} {unit} – {GLOBAL_DICT[lang]['deep-time-today']}"
        else:
            span = f"{figure} {unit}"
        return f"{GLOBAL_DICT[lang]['deep-time-range'].capitalize()}: {span}"

    def locality_line(loc: Dict, lang: str) -> str:
        """Flag, country, interval and age, on one line."""
        country = geodata["countries"].get(loc.get("country"), {}).get("name", {}).get(lang, "")
        place = f"{country_to_flag_emoji(loc.get('country', ''))} {country}".strip()
        return " · ".join(p for p in (place, _format_age_text(loc.get("age"), lang)) if p)

    taxon_dates = key_add_dates("jsondata/taxonomy.json")
    for key, taxon_link in taxon_links.items():
        if key not in taxon_dates:
            LOGGER.warning(f"Feed: no add date for taxon {key}")
            continue
        taxon = taxa[key]
        page = f"{taxon_link['link']}.html"
        content = {}
        art = f"images/thumbnails/{taxon['name']['el'].capitalize()}.jpg"
        # Art and silhouette side by side, together filling the row. The share is
        # a width attribute: Liferea drops percentages given in style.
        def share(src: str, percent: int) -> str:
            return f'<img src="{src}" alt="" width="{percent}%" align="middle">'
        cells = []
        if (SITE_ROOT / art).exists():
            cells.append(share(site_url(art), 62 if icons.get(key) else 100))
        if icons.get(key):
            cells.append(share(icons[key], 32 if cells else 50))
        row = f"<p>{' '.join(cells)}</p>" if cells else ""
        for lang in LANGUAGE_CODES:
            html = row
            if taxon.get("age"):
                html += f"<p>{html_lib.escape(known_range(taxon['age'], lang))}</p>"
            content[lang] = html + paragraphs(taxon.get("description", {}).get(lang) or [], lang)
        items.append(FeedItem(
            page=page,
            date=taxon_dates[key],
            titles={lang: taxon_title(key, lang) for lang in LANGUAGE_CODES if key in names[lang]},
            content_html=content,
        ))

    locality_dates = key_add_dates("jsondata/geochronology.json")
    for loc_id, loc_samples in samples_by_locality.items():
        if loc_id not in locality_dates:
            LOGGER.warning(f"Feed: no add date for locality {loc_id}")
            continue
        loc = geodata["localities"][loc_id]
        page = f"localities/{loc_id}.html"
        content = {}
        n = len(loc_samples)
        for lang in LANGUAGE_CODES:
            count = f"{count_label(n, lang)} {GLOBAL_DICT[lang]['count-specimen' if n == 1 else 'count-specimens']} →"
            highlights = loc.get("paleoecology_highlights", {}).get(lang, "")
            description = loc.get("description", {}).get(lang) or []
            fossil_types = loc.get("fossil_types", {}).get(lang, "")
            specimens = thumb_row([
                (f"{s.preview_images[0]['images_dir']}/thumbs_dir/{s.preview_images[0]['filename']}_thumb.jpg",
                 page_url(page, lang, f"sample-{s.sample_id}"))
                for s in loc_samples if s.preview_images
            ][:8], height=72)
            content[lang] = (
                image(f"images/localities/thumbnails/{loc_id}.jpg")
                + f"<p>{html_lib.escape(locality_line(loc, lang))}</p>"
                + (f"<p><em>{text(highlights, lang)}</em></p>" if highlights else "")
                + (f"<p><strong>{html_lib.escape(GLOBAL_DICT[lang]['fossil_types-label'])}:</strong> "
                   f"{text(fossil_types, lang)}</p>" if fossil_types else "")
                + (teaser(description[0], page, lang) if description else "")
                + specimens
                + f"<p><strong>{link(page, lang, count)}</strong></p>"
            )
        items.append(FeedItem(
            page=page,
            date=locality_dates[loc_id],
            titles={lang: n for lang, n in loc["name"].items() if n},
            content_html=content,
        ))

    for date, sample in dated_samples():
        loc = geodata["localities"].get(sample.locality, {})
        photos = sample.display_images
        sample_page_file = doc_file(sample_page(sample))
        titles, content = {}, {}
        for lang in LANGUAGE_CODES:
            taxon_names = [
                (unknown_taxon_dict["name"].get(lang, "").capitalize() if key == "unclassified"
                 else names[lang].get(key, ""))
                for key in sample.section_keys
            ]
            if not all(taxon_names):
                continue
            titles[lang] = f"{LANGUAGES[lang]['sample_word']} {sample.sample_id} · {', '.join(taxon_names)}"
            taxon_pages = [
                "unclassified.html" if key == "unclassified" else f"{taxon_links[key]['link']}.html"
                for key in sample.section_keys
            ]
            facts = [", ".join(link(p, lang, n) for p, n in zip(taxon_pages, taxon_names))]
            if loc.get("name", {}).get(lang):
                facts.append(link(f"localities/{sample.locality}.html", lang, loc["name"][lang]))
            html = f"<p>{' · '.join(facts)}</p>"
            if loc:
                html += f"<p>{html_lib.escape(locality_line(loc, lang))}</p>"
            # A run of photos sharing one caption gets it once, under the last.
            captions = [p.get("caption", {}).get(lang, "") for p in photos]
            for i, photo in enumerate(photos):
                stem = f"{photo['images_dir']}/{photo['filename']}"
                webp = f"{photo['images_dir']}/webp_dir/{photo['filename']}.webp"
                html += image(webp if (SITE_ROOT / webp).exists() else f"{stem}.jpg",
                              href=page_url(sample_page_file, lang, f"sample-{sample.sample_id}"))
                if captions[i] and captions[i] != (captions[i + 1] if i + 1 < len(captions) else None):
                    html += f"<p><em>{text(captions[i], lang)}</em></p>"
            content[lang] = html
        items.append(FeedItem(
            page=sample_page_file,
            fragment=f"sample-{sample.sample_id}",
            date=date,
            titles=titles,
            content_html=content,
        ))

    entries: Dict[str, List[Tuple[str, frontmatter.Post]]] = {}
    for md in sorted((SITE_ROOT / "journal/entries").glob("*.md")):
        slug, lang = md.stem.rsplit("-", 1)
        entries.setdefault(slug, []).append((lang.lower(), frontmatter.load(md)))
    for slug, posts in entries.items():
        page = f"journal/{slug}.html"
        media = f"journal/media/{slug}"
        content = {}
        for lang, post in posts:
            # The entry's photos in reading order, as a strip under the cover.
            photos = dict.fromkeys(re.findall(
                rf'media/{re.escape(slug)}/([^"\s)/]+)\.(?:jpe?g|png)', post.content))
            photos.pop("cover", None)
            strip = thumb_row([(f"{media}/thumbs_dir/{p}_thumb.jpg", page_url(page, lang, f"photo-{p}"))
                               for p in photos])
            # The first prose paragraph: not a heading, a figure or a list. A heading
            # may sit on the line right above it, without a blank line between.
            blocks = ("\n".join(l for l in b.splitlines() if not l.startswith("#")).strip()
                      for b in post.content.split("\n\n"))
            first = next((b for b in blocks if b and b[0] not in "<!|>-*0123456789"), "")
            content[lang] = (image(f"{media}/cover.jpg", href=page_url(page, lang))
                             + strip
                             + paragraphs([post.metadata.get("summary", "")], lang)
                             + (teaser(first, page, lang) if first else ""))
        items.append(FeedItem(
            page=page,
            date=f"{min(str(post.metadata['date']) for _, post in posts)}T00:00:00Z",
            titles={lang: post.metadata["title"] for lang, post in posts},
            content_html=content,
        ))

    write_feeds(items)


def generate_cyp_audio():
    """Synthesize any missing Cypriot narration audio (best-effort).

    Shells out because synthesis needs onnxruntime and the voice, which the site
    venv lacks: locally the variety-tts venv, in CI this same interpreter (see
    VARIETY_TTS_PYTHON / VARIETY_TTS_MODEL).

    Skips rather than fails, so a contributor without the voice can still build.
    The workflows run check_cyp_audio afterwards and fail there instead.
    """
    py = os.environ.get("VARIETY_TTS_PYTHON") or str(
        Path.home() / "projects" / "variety-tts" / ".venv" / "bin" / "python"
    )
    script = SITE_ROOT / "pyscripts" / "tts_audio" / "generate_cyp_audio.py"
    # A venv path (local) or a bare command on PATH (CI).
    interpreter = py if Path(py).exists() else shutil.which(py)
    if not interpreter:
        LOGGER.warning(
            "Skipping Cypriot audio: no interpreter at %s "
            "(set VARIETY_TTS_PYTHON to override).", py)
        return
    try:
        result = subprocess.run([interpreter, str(script)], capture_output=True, text=True)
    except OSError:
        LOGGER.exception("Skipping Cypriot audio: could not launch %s", py)
        return
    if result.returncode != 0:
        LOGGER.warning("Cypriot audio generation failed (exit %d):\n%s",
                       result.returncode, result.stderr.strip())
        return
    # At INFO, not DEBUG: a paragraph can fail while the run still exits 0, and
    # that warning is the only account of why check_cyp_audio then fails.
    LOGGER.info("Cypriot audio:\n%s", (result.stdout + result.stderr).strip())


@click.command()
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Increase verbosity (-v for DEBUG, default is INFO)"
)
def main(verbose):
    """Generate site pages and content."""
    # Configure logging based on verbosity
    if verbose:
        LOGGER.setLevel(logging.DEBUG)
        logging.getLogger("pyscripts.site_generator.sitemap_generator").setLevel(logging.DEBUG)
    logging.basicConfig(
        format='%(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    
    with open(SITE_ROOT / "jsondata/taxonomy.json", "r") as f:
        taxonomy_info = json.load(f)
    # templates/{header,footer}.html — the standalone fallback copies
    generate_chrome_fallback_files()
    LOGGER.debug("Generated chrome fallback files.")
    # Clean up the per-language mirrors, so a page removed from the taxonomy or a
    # language dropped from languages.json does not leave orphans behind.
    for code in LANGUAGE_CODES:
        if code != DEFAULT_LANG:
            subprocess.run(["rm", "-rf", SITE_ROOT / code])
    LOGGER.debug("Cleaned up language mirrors.")
    # Clean up old taxonomy tree files
    LOGGER.debug("Cleaning up taxonomic tree...")
    subprocess.run(["rm", "-rf", SITE_ROOT / "tree"])
    os.mkdir(SITE_ROOT / "tree")
    LOGGER.debug("Generating new taxonomic tree...")
    # tree/*/<taxon>.<html/json>
    for taxon, taxon_dict in taxonomy_info.items():
        taxon_dir = SITE_ROOT / "tree" / taxon
        taxon_dir.mkdir(parents=True, exist_ok=True)
        generate_taxonomy_tree_files(taxon_dir, taxon, taxon_dict)
    # /unclassified.html + /unclassified.json
    generate_unknown_samples_files()
    LOGGER.debug('Generated "Unclassified" page.')
    # search_index.json (header search: taxa + localities)
    generate_search_index_json()
    LOGGER.debug('Generated "search_index.json".')
    # random-sample.json
    generate_random_samples_json()
    LOGGER.debug('Generated "random_samples.json".')
    # taxa_names.json (taxon display names for breadcrumbs / sidebar tree)
    generate_taxa_names_json()
    LOGGER.debug('Generated "taxa_names.json".')
    # map
    generate_map_page()
    LOGGER.debug('Generated Map page.')
    # gallery: now the collection's slideshow
    generate_gallery_redirect()
    # generate locality pages
    generate_locality_pages()
    LOGGER.debug('Generated locality pages.')
    # generate journal entries
    build_journal()
    LOGGER.debug('Generated journal pages.')
    # generate quiz page (before sitemap so it's included)
    generate_quiz_html()
    generate_collection_html()
    LOGGER.debug('Generated Quiz page.')
    # generate cookies / transparency page
    generate_cookies_html()
    LOGGER.debug('Generated Cookies page.')
    # generate acknowledgements page (before sitemap so it's included)
    generate_acknowledgements_html()
    LOGGER.debug('Generated Acknowledgements page.')
    # generate the 404 page (kept out of the sitemap: it is not an address)
    generate_404_html()
    LOGGER.debug('Generated 404 page.')
    # generate sitemap.xml
    sitemap_generator_main()
    LOGGER.debug('Generated Sitemap')
    # generate index.html + index.json
    generate_index_html()
    LOGGER.debug('Generated Homepage')
    # The homepage reads its "recently updated" list out of the sitemap, so the sitemap
    # has to be written first — which leaves the homepage itself missing from it. Write
    # it again now that every page exists. (Before per-language pages this went unnoticed:
    # index.html was picked up from the previous build, so only a first-ever build was
    # short an entry.)
    sitemap_generator_main()
    LOGGER.debug('Regenerated Sitemap with the homepage included')
    generate_feeds()
    LOGGER.debug('Generated Atom feeds')
    # synthesize any missing Cypriot narration audio (reads the page JSON above)
    generate_cyp_audio()
    # Every page link built in JavaScript has to go through documentHref, or it lands
    # the reader back in the default language. That went wrong independently in seven
    # places, so it is checked rather than remembered.
    if check_page_links_main() != 0:
        raise SystemExit("Page-link check failed (see above).")
    LOGGER.debug("Page links checked.")
    LOGGER.debug('Generated Cypriot audio')

if __name__ == "__main__":
    main()
