#!/usr/bin/env python3
"""
Code of Maryland Regulations (COMAR) Scraper

Scrapes regulations from Cornell LII's Maryland regulations section, limited
to a configurable scope of COMAR citation prefixes (default: housing and
construction). Extends BaseRegulationsScraper for shared crawling/caching/
progress logic.

COMAR hierarchy: Title > [Part] > Subtitle > Chapter > Regulation
(e.g. COMAR 09.12.51.08). Title 26 inserts a Part level that has no
citation of its own. Regulations are stored at hierarchy_level 'section'
in comar_section, like nycrr_section / njac_section.
"""

import json
import re
from datetime import date, datetime
from typing import Dict, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from config import (
    MD_SCRAPED_DATA_DIR,
    MD_INDIVIDUAL_REGULATIONS_DIR,
    MD_REGULATIONS_CACHE_FILE,
    MD_REGULATIONS_COMPLETE_FILE,
)
from scripts.scraper_utils import (
    extract_text_smart,
    clean_regulation_text,
    convert_tables_to_markdown,
)
from scripts.base_regulations_scraper import BaseRegulationsScraper, BaseFullPipeline, run_scraper_main

BASE_URL = "https://www.law.cornell.edu/regulations/maryland"

# COMAR citation prefixes to scrape. A prefix may be a title ("05"), subtitle
# ("09.08") or chapter ("09.12.51"). Building codes moved from Title 05 (DHCD)
# to 09.12.5x (Labor) in 2019; the old 05.02 / 05.16 pages are renumbered stubs.
HOUSING_CONSTRUCTION_SCOPE = [
    # Housing programs (DHCD)
    "05.03", "05.04", "05.05", "05.06", "05.10", "05.12", "05.19", "05.21", "05.22",
    # Building codes (Building Codes Administration, Labor)
    "09.12.50", "09.12.51", "09.12.52", "09.12.53", "09.12.54",
    "09.12.55", "09.12.56", "09.12.57", "09.12.58",
    # Construction trades and home improvement licensing
    "09.08", "09.09", "09.15", "09.20", "09.36",
    # Lead in rental housing
    "26.16",
    # State Fire Prevention Code
    "29.06",
    # --- Extended: adjacent areas ---
    # DHCD general provisions and revitalization programs
    "05.01", "05.20",
    # Design professions and real estate
    "09.11", "09.21", "09.23",
    # Elevators, escalators, personnel hoists
    "09.35", "09.12.81", "09.12.82", "09.12.83",
    # Affordable housing land trusts
    "18.17",
    # Residential hazards, stormwater/sediment, building energy performance
    "26.02", "26.17", "26.28",
    # State Fire Marshal
    "29.07",
    # Land use (Department of Planning)
    "34.03",
]


# =============================================================================
# CITATION / SCOPE HELPERS
# =============================================================================

def citation_from_url(url: str) -> Optional[str]:
    """
    Derive the COMAR citation a Cornell URL points to.

    - .../title-05                                   -> "05"
    - .../title-26/part-3                            -> "26" (parts have no citation)
    - .../title-05/subtitle-02                       -> "05.02"
    - .../title-05/subtitle-02/chapter-05.02.07      -> "05.02.07"
    - .../COMAR-05-02-07-08                          -> "05.02.07.08"
    - .../COMAR-29-06-01-11-1                        -> "29.06.01.11-1" (inserted regulation)
    - .../Md-Code-Regs-29.06.01.02                   -> "29.06.01.02" (alternate version page)
    - .../Md-Code-Regs-tit-05-subtit-02-ch-05.02.05  -> "05.02.05" (repealed chapter)
    """
    path = url.split('/regulations/maryland', 1)[-1]

    m = re.search(r'/COMAR-([0-9A-Z]+)-(\d+)-(\d+)-(\d+)(?:-(\d+))?$', path)
    if m:
        citation = '.'.join(m.groups()[:4])
        return f"{citation}-{m.group(5)}" if m.group(5) else citation
    m = re.search(r'/Md-Code-Regs-([0-9A-Z]+\.\d+\.\d+\.\d+(?:-\d+)?)$', path)
    if m:
        return m.group(1)
    m = re.search(r'-ch-([0-9A-Z]+\.\d+\.\d+)$', path)
    if m:
        return m.group(1)
    m = re.search(r'/chapter-([0-9A-Z]+\.\d+\.\d+)$', path)
    if m:
        return m.group(1)
    m = re.match(r'^/title-([0-9A-Z]+)(?:/part-\d+)?/subtitle-([0-9A-Z]+)$', path)
    if m:
        return f"{m.group(1)}.{m.group(2)}"
    m = re.match(r'^/title-([0-9A-Z]+)(?:/part-\d+)?$', path)
    if m:
        return m.group(1)
    return None


def in_scope(citation: Optional[str], scope: list[str]) -> bool:
    """True if the citation is inside a scope prefix, or is an ancestor container of one."""
    if citation is None:
        return False
    for prefix in scope:
        if citation == prefix or citation.startswith(prefix + '.') or prefix.startswith(citation + '.'):
            return True
    return False


def part_in_scope(url: str, link_text: str, scope: list[str]) -> bool:
    """
    Parts (Title 26) have no citation, but their link text gives a subtitle
    range, e.g. "Part 3 - SUBTITLES 13-18 (Subtitle 13 to 18)". Keep a part
    only if a scoped subtitle falls inside that range.
    """
    title = citation_from_url(url)
    m = re.search(r'\(Subtitle\s+(\d+)\s+to\s+(\d+)\)', link_text)
    if title is None or not m:
        return in_scope(title, scope)  # can't tell from the text; fall back to the title check
    low, high = int(m.group(1)), int(m.group(2))
    for prefix in scope:
        parts = prefix.split('.')
        if parts[0] == title and len(parts) > 1 and low <= int(parts[1]) <= high:
            return True
    return False


# =============================================================================
# HIERARCHY PARSING
# =============================================================================

def parse_breadcrumb(soup: BeautifulSoup) -> Dict:
    """
    Parse the breadcrumb navigation into COMAR hierarchy fields.

    Example (Title 26 has the extra Part level):
      LII > State Regulations > Maryland Code of Regulations
        > Title 26 - DEPARTMENT OF ENVIRONMENT
        > Part 3 - SUBTITLES 13-18
        > Subtitle 16 - LEAD
        > Md. Code Regs. tit. 26, pt. 3, subtit. 16, ch. 26.16.02 - Reduction of Lead Risk in Housing
        > Md. Code Regs. 26.16.02.02 - Incorporation by Reference
    """
    result = {
        'comar_title': None, 'comar_title_name': None,
        'comar_part': None, 'comar_part_name': None,
        'comar_subtitle': None, 'comar_subtitle_name': None,
        'comar_chapter': None, 'comar_chapter_name': None,
        'comar_section': None, 'comar_section_name': None,
        'hierarchy_level': None,
        'hierarchy_path': None,
    }

    breadcrumb = soup.find('ol', class_='breadcrumb')
    if not breadcrumb:
        return result

    items = [li.get_text(strip=True) for li in breadcrumb.find_all('li')]
    items = [t for t in items if t]
    if items:
        result['hierarchy_path'] = ' > '.join(items)

    last_level = None
    for text in items:
        if text in ('LII', 'State Regulations', 'Maryland Code of Regulations'):
            continue

        m = re.match(r'^Title\s+([0-9A-Z]+)\s*(?:-\s*(.+))?$', text)
        if m:
            result['comar_title'], result['comar_title_name'] = m.group(1), m.group(2)
            last_level = 'title'
            continue

        m = re.match(r'^Part\s+(\d+)\s*(?:-\s*(.+))?$', text)
        if m:
            result['comar_part'], result['comar_part_name'] = m.group(1), m.group(2)
            last_level = 'part'
            continue

        m = re.match(r'^Subtitle\s+([0-9A-Z]+)\s*(?:-\s*(.+))?$', text)
        if m:
            result['comar_subtitle'], result['comar_subtitle_name'] = m.group(1), m.group(2)
            last_level = 'subtitle'
            continue

        # Chapter: "Md. Code Regs. tit. 05, subtit. 02, ch. 05.02.07 - NAME"
        m = re.search(r'ch\.\s*([0-9A-Z]+\.\d+\.\d+)\s*(?:-\s*(.+))?$', text)
        if m:
            result['comar_chapter'], result['comar_chapter_name'] = m.group(1), m.group(2)
            last_level = 'chapter'
            continue

        # Regulation: "Md. Code Regs. 05.02.07.08 - NAME" or "... 29.06.01.11-1 - NAME"
        m = re.search(r'Md\. Code Regs\.\s*([0-9A-Z]+\.\d+\.\d+\.\d+(?:-\d+)?)\s*(?:-\s*(.+))?$', text)
        if m:
            result['comar_section'], result['comar_section_name'] = m.group(1), m.group(2)
            last_level = 'section'
            continue

    result['hierarchy_level'] = last_level
    return result


EFFECTIVE_RE = re.compile(r'^\[Effective (until )?(\d{1,2}/\d{1,2}/\d{4})\]\s*')


def resolve_version(name: Optional[str], today: Optional[date] = None) -> tuple[bool, Optional[str]]:
    """
    Cornell publishes amended regulations as two pages:
      "[Effective until 6/23/2025] Purpose"  (old text)
      "[Effective 6/23/2025] Purpose"        (new text; link text adds ", version 2")
    Returns (is_current, name_without_marker). Unmarked names are always current.
    """
    if not name:
        return True, name
    m = EFFECTIVE_RE.match(name)
    if not m:
        return True, name
    today = today or date.today()
    boundary = datetime.strptime(m.group(2), '%m/%d/%Y').date()
    is_current = today < boundary if m.group(1) else today >= boundary
    return is_current, name[m.end():]


def extract_content(soup: BeautifulSoup) -> str:
    """Extract page text.

    Regulation pages: the regulation text, or '' for stubs (renumbered/repealed
    pages with notes only). Container pages (title/part/subtitle/chapter): the
    table of contents plus notes (effective dates, authority), which the
    summarizer uses as the container's intro text.
    """
    reg_content = soup.find('div', class_='statereg-text')
    if reg_content:
        convert_tables_to_markdown(reg_content)
        return extract_text_smart(reg_content)

    if parse_breadcrumb(soup)['hierarchy_level'] == 'section':
        return ""
    blocks = [soup.find('div', class_='toc'), soup.find('div', class_='statereg-notes')]
    return "\n\n".join(extract_text_smart(b) for b in blocks if b)


def build_record(url: str, soup: BeautifulSoup, content: str) -> Optional[Dict]:
    """Build a regulation dict from a parsed page, or None if it isn't a COMAR document."""
    hierarchy = parse_breadcrumb(soup)
    if not hierarchy['comar_title']:
        return None  # Maryland index page or unrelated page

    # Sections without regulation text are renumbered/repealed stubs
    if hierarchy['hierarchy_level'] == 'section' and not content:
        return None

    # Keep only the version in effect today
    is_current, hierarchy['comar_section_name'] = resolve_version(hierarchy['comar_section_name'])
    if not is_current:
        return None

    title_elem = soup.find('h1') or soup.find('title')
    title = title_elem.get_text(strip=True) if title_elem else "No title found"

    record = {
        'url': url,
        'title': title,
        'content': content,
        'cleaned_content': clean_regulation_text(content) if content else "",
        'url_type': 'regulation' if hierarchy['hierarchy_level'] == 'section' else (hierarchy['hierarchy_level'] or 'unknown'),
        'parent_source_index': None,
        'scraped_from_url': None,
    }
    record.update(hierarchy)
    return record


def process_cached_file(file_path: str) -> Optional[Dict]:
    """Process a single cached HTML file. Used for parallel processing."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            cached_data = json.load(f)
        if 'html' not in cached_data or 'url' not in cached_data:
            return None
        if not in_scope(citation_from_url(cached_data['url']), HOUSING_CONSTRUCTION_SCOPE):
            return None
        soup = BeautifulSoup(cached_data['html'], 'html.parser')
        return build_record(cached_data['url'], soup, extract_content(soup))
    except Exception:
        return None


# =============================================================================
# MD SCRAPER (extends base)
# =============================================================================

class MDRegulationsScraper(BaseRegulationsScraper):
    def __init__(self, cache_dir=None, scope: Optional[list[str]] = None):
        self.scope = scope or HOUSING_CONSTRUCTION_SCOPE
        super().__init__(
            base_url=BASE_URL,
            default_cache_dir=MD_SCRAPED_DATA_DIR,
            cache_dir=cache_dir,
        )

    def parse_main_page(self):
        """Return the title pages that contain at least one scope prefix."""
        html = self.get_page(self.base_url)
        if not html:
            return []

        soup = BeautifulSoup(html, 'html.parser')
        title_links = []
        for link in soup.find_all('a', href=True):
            full_url = urljoin(self.base_url, link['href'])
            if not re.search(r'/regulations/maryland/title-[0-9A-Z]+$', full_url):
                continue
            if in_scope(citation_from_url(full_url), self.scope) and full_url not in self.visited_urls:
                title_links.append({'title': link.get_text(strip=True), 'url': full_url, 'type': 'title'})
        return title_links

    def find_regulation_links(self, soup, base_url):
        """Follow only Maryland links whose citation is in scope (or an ancestor of it)."""
        links = []
        seen = set()
        for link in soup.find_all('a', href=True):
            full_url = urljoin(base_url, link['href']).split('#')[0].split('?')[0]
            if '/regulations/maryland/' not in full_url or full_url in seen:
                continue
            seen.add(full_url)
            if full_url in self.visited_urls:
                continue
            link_text = link.get_text(strip=True)
            if not in_scope(citation_from_url(full_url), self.scope):
                continue
            if self.classify_url(full_url) == 'part' and not part_in_scope(full_url, link_text, self.scope):
                continue
            links.append({
                'title': link_text,
                'url': full_url,
                'type': self.classify_url(full_url),
            })
        return links

    def scrape_regulation_content(self, url):
        html = self.get_page(url)
        if not html:
            return None
        soup = BeautifulSoup(html, 'html.parser')
        return build_record(url, soup, extract_content(soup))

    def clean_regulation_text(self, content):
        return clean_regulation_text(content)

    def classify_url(self, url):
        if '/COMAR-' in url:
            return 'regulation'
        if '/chapter-' in url or '-ch-' in url:
            return 'chapter'
        if '/subtitle-' in url:
            return 'subtitle'
        if '/part-' in url:
            return 'part'
        if '/title-' in url:
            return 'title'
        return 'unknown'

    def link_parent_source_indices(self, data):
        """Link each document to its parent via the breadcrumb path."""
        print("Linking parent_source_index for all documents...")

        def normalize(path):
            return re.sub(r'\s+', ' ', path).strip() if path else path

        path_to_idx = {
            normalize(item['hierarchy_path']): item['source_index']
            for item in data
            if item.get('hierarchy_path') and item.get('hierarchy_level') and item.get('source_index') is not None
        }

        linked = 0
        for item in data:
            path = normalize(item.get('hierarchy_path'))
            if not path or ' > ' not in path:
                continue
            parent_idx = path_to_idx.get(path.rsplit(' > ', 1)[0])
            if parent_idx is not None:
                item['parent_source_index'] = parent_idx
                linked += 1

        print(f"  Linked {linked}/{len(data)} documents to parents")
        return data


# =============================================================================
# MD FULL PIPELINE (extends base)
# =============================================================================

MD_HIERARCHY_FIELDS = [
    'comar_title', 'comar_title_name',
    'comar_part', 'comar_part_name',
    'comar_subtitle', 'comar_subtitle_name',
    'comar_chapter', 'comar_chapter_name',
    'comar_section', 'comar_section_name',
]


class FullPipeline(BaseFullPipeline):
    state_code = 'MD'
    state_name = 'Maryland'
    scraped_data_dir = MD_SCRAPED_DATA_DIR
    individual_dir = MD_INDIVIDUAL_REGULATIONS_DIR
    cache_file = MD_REGULATIONS_CACHE_FILE
    complete_file = MD_REGULATIONS_COMPLETE_FILE
    hierarchy_prefix = 'comar'
    hierarchy_fields = MD_HIERARCHY_FIELDS

    def create_scraper(self):
        return MDRegulationsScraper()

    def process_cached_file_fn(self):
        return process_cached_file


def main():
    run_scraper_main(FullPipeline, MD_SCRAPED_DATA_DIR, 'MD')


if __name__ == "__main__":
    main()
