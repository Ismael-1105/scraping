import os
import re
from urllib.parse import urljoin, urlparse
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright


load_dotenv(Path(__file__).resolve().with_name(".env"))


def _env_int(name: str, default: int) -> int:
    raw_value = os.getenv(name, "").strip()
    if not raw_value:
        return default
    try:
        return int(raw_value)
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    raw_value = os.getenv(name, "").strip().lower()
    if not raw_value:
        return default
    return raw_value in {"1", "true", "yes", "on"}

LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "").strip()
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "").strip()
LINKEDIN_BASE_URL = os.getenv("LINKEDIN_BASE_URL", "https://www.linkedin.com").rstrip("/")
LINKEDIN_PROFILE_URL = os.getenv("LINKEDIN_PROFILE_URL", "").strip()
LINKEDIN_BLOCK_SIZE = max(1, _env_int("LINKEDIN_BLOCK_SIZE", 100))
PLAYWRIGHT_DEFAULT_TIMEOUT_MS = max(1000, _env_int("PLAYWRIGHT_DEFAULT_TIMEOUT_MS", 8000))
PLAYWRIGHT_NAV_TIMEOUT_MS = max(2000, _env_int("PLAYWRIGHT_NAV_TIMEOUT_MS", 15000))
PLAYWRIGHT_NETWORKIDLE_TIMEOUT_MS = max(0, _env_int("PLAYWRIGHT_NETWORKIDLE_TIMEOUT_MS", 2500))
PLAYWRIGHT_BLOCK_HEAVY_ASSETS = _env_bool("PLAYWRIGHT_BLOCK_HEAVY_ASSETS", True)

PROFILE_TARGET_ROLE = os.getenv("PROFILE_TARGET_ROLE", "").strip()
PROFILE_TARGET_SENIORITY = os.getenv("PROFILE_TARGET_SENIORITY", "").strip().lower()
PROFILE_YEARS_EXPERIENCE = max(0, _env_int("PROFILE_YEARS_EXPERIENCE", 0))
PROFILE_REMOTE_PREFERENCE = os.getenv("PROFILE_REMOTE_PREFERENCE", "any").strip().lower()


REMOTE_KEYWORDS = {
    "remote",
    "remoto",
    "teletrabajo",
    "work from home",
    "home office",
    "hybrid",
    "hibrido",
    "híbrido",
}

SENIORITY_KEYWORDS = {
    "intern": "Prácticas",
    "trainee": "Trainee",
    "junior": "Junior",
    "jr": "Junior",
    "mid": "Mid",
    "semi senior": "Semi senior",
    "semi-senior": "Semi senior",
    "senior": "Senior",
    "sr": "Senior",
    "lead": "Lead",
    "principal": "Principal",
}

JOB_LINK_HINTS = (
    "job",
    "jobs",
    "career",
    "careers",
    "vacancy",
    "vacancies",
    "position",
    "positions",
    "work-with-us",
    "apply",
    "empleo",
    "oferta",
    "trabaja",
)

JOB_NOISE_TEXT = {
    "home",
    "login",
    "log in",
    "sign in",
    "signup",
    "register",
    "about",
    "contact",
    "privacy",
    "terms",
    "cookies",
    "help",
    "support",
    "blog",
}

SENIORITY_ORDER = {
    "prácticas": 0,
    "practicas": 0,
    "trainee": 1,
    "junior": 2,
    "mid": 3,
    "semi senior": 3,
    "senior": 4,
    "lead": 5,
    "principal": 6,
}


def parse_env_list(name: str) -> list[str]:
    raw_value = os.getenv(name, "")
    if not raw_value.strip():
        return []
    return [item.strip().lower() for item in re.split(r"[,;|]", raw_value) if item.strip()]


PROFILE_REQUIRED_SKILLS = parse_env_list("PROFILE_REQUIRED_SKILLS")
PROFILE_PREFERRED_SKILLS = parse_env_list("PROFILE_PREFERRED_SKILLS")
PROFILE_EXCLUDED_TERMS = parse_env_list("PROFILE_EXCLUDED_TERMS")
PROFILE_PREFERRED_LOCATIONS = parse_env_list("PROFILE_PREFERRED_LOCATIONS")
PROFILE_LANGUAGES = parse_env_list("PROFILE_LANGUAGES")

TECH_KEYWORDS = [
    "python", "fastapi", "django", "flask", "sql", "postgresql", "mysql", "mongodb",
    "docker", "kubernetes", "aws", "azure", "gcp", "redis", "git", "linux",
    "node", "typescript", "javascript", "react", "java", "spring", "c#", ".net",
    "pytest", "unittest", "ci/cd", "api", "rest", "graphql",
]

PROFILE_CACHE: dict | None = None


def prepare_page(page) -> None:
    page.set_default_timeout(PLAYWRIGHT_DEFAULT_TIMEOUT_MS)
    page.set_default_navigation_timeout(PLAYWRIGHT_NAV_TIMEOUT_MS)

    if PLAYWRIGHT_BLOCK_HEAVY_ASSETS:
        blocked_types = {"image", "media", "font"}

        def route_handler(route):
            if route.request.resource_type in blocked_types:
                route.abort()
            else:
                route.continue_()

        page.route("**/*", route_handler)


def safe_wait_ready(page) -> None:
    try:
        page.wait_for_load_state("domcontentloaded", timeout=PLAYWRIGHT_NAV_TIMEOUT_MS)
    except Exception:
        return

    if PLAYWRIGHT_NETWORKIDLE_TIMEOUT_MS <= 0:
        return

    try:
        page.wait_for_load_state("networkidle", timeout=PLAYWRIGHT_NETWORKIDLE_TIMEOUT_MS)
    except Exception:
        # En LinkedIn networkidle puede tardar demasiado por requests continuas.
        return

def scrape_static(url: str) -> tuple[dict, str]:
    ensure_linkedin_url(url)
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        return parse_soup(soup, url), res.text
    except Exception:
        return scrape_dynamic(url)

def scrape_dynamic(url: str) -> tuple[dict, str]:
    ensure_linkedin_url(url)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        prepare_page(page)
        sign_in_to_linkedin(page)
        page.goto(url, wait_until="domcontentloaded", timeout=PLAYWRIGHT_NAV_TIMEOUT_MS)
        safe_wait_ready(page)
        html = page.content()
        browser.close()
    soup = BeautifulSoup(html, "html.parser")
    return parse_soup(soup, url), html


def ensure_linkedin_url(url: str) -> None:
    hostname = urlparse(url).netloc.lower()
    if "linkedin.com" not in hostname:
        raise ValueError("Solo se admiten URLs de LinkedIn.")


def sign_in_to_linkedin(page) -> None:
    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        return

    page.goto(f"{LINKEDIN_BASE_URL}/login", wait_until="domcontentloaded", timeout=PLAYWRIGHT_NAV_TIMEOUT_MS)
    safe_wait_ready(page)

    try:
        page.fill('input[name="session_key"]', LINKEDIN_EMAIL, timeout=4000)
        page.fill('input[name="session_password"]', LINKEDIN_PASSWORD, timeout=4000)
        page.click('button[type="submit"]', timeout=4000)
        safe_wait_ready(page)
    except Exception:
        # LinkedIn puede mostrar CAPTCHA, 2FA o una experiencia distinta según la región/cuenta.
        # Si eso ocurre, dejamos continuar el scrape con la sesión disponible.
        return


def _extract_profile_url(page) -> str:
    selectors = [
        'a[data-test-global-nav-link="profile"]',
        'a[href*="/in/"]',
    ]

    for selector in selectors:
        locator = page.locator(selector)
        if locator.count() > 0:
            href = locator.first.get_attribute("href")
            if href and "/in/" in href:
                return urljoin(LINKEDIN_BASE_URL + "/", href)

    return ""


def _extract_top_skills(profile_text: str, max_items: int) -> list[str]:
    corpus = profile_text.lower()
    hits = [(keyword, corpus.count(keyword)) for keyword in TECH_KEYWORDS if keyword in corpus]
    hits.sort(key=lambda item: (-item[1], item[0]))
    return [keyword for keyword, _ in hits[:max_items]]


def _extract_years_experience(profile_text: str) -> int:
    matches = re.findall(r"(\d{1,2})\s*\+?\s*(?:years|yrs|años|anos)", profile_text.lower())
    if not matches:
        return 0
    return max(int(value) for value in matches)


def scrape_linkedin_profile_preferences(force_refresh: bool = False) -> dict:
    global PROFILE_CACHE

    if PROFILE_CACHE is not None and not force_refresh:
        return PROFILE_CACHE

    profile = {
        "target_role": PROFILE_TARGET_ROLE,
        "target_seniority": PROFILE_TARGET_SENIORITY,
        "years_experience": PROFILE_YEARS_EXPERIENCE,
        "remote_preference": PROFILE_REMOTE_PREFERENCE,
        "required_skills": PROFILE_REQUIRED_SKILLS,
        "preferred_skills": PROFILE_PREFERRED_SKILLS,
        "excluded_terms": PROFILE_EXCLUDED_TERMS,
        "preferred_locations": PROFILE_PREFERRED_LOCATIONS,
        "languages": PROFILE_LANGUAGES,
    }

    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        PROFILE_CACHE = profile
        return profile

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            prepare_page(page)
            sign_in_to_linkedin(page)

            profile_url = LINKEDIN_PROFILE_URL
            if not profile_url:
                page.goto(f"{LINKEDIN_BASE_URL}/feed/", wait_until="domcontentloaded", timeout=PLAYWRIGHT_NAV_TIMEOUT_MS)
                safe_wait_ready(page)
                profile_url = _extract_profile_url(page)

            if profile_url:
                page.goto(profile_url, wait_until="domcontentloaded", timeout=PLAYWRIGHT_NAV_TIMEOUT_MS)
                safe_wait_ready(page)

                headline = ""
                if page.locator("h1").count() > 0:
                    headline = page.locator("h1").first.inner_text().strip()

                body_text = page.locator("body").inner_text() if page.locator("body").count() > 0 else ""
                profile_text = f"{headline}\n{body_text}".strip()

                if not profile["target_role"] and headline:
                    profile["target_role"] = headline

                if not profile["required_skills"]:
                    profile["required_skills"] = _extract_top_skills(profile_text, 5)

                if not profile["preferred_skills"]:
                    profile["preferred_skills"] = _extract_top_skills(profile_text, 10)

                if not profile["years_experience"]:
                    profile["years_experience"] = _extract_years_experience(profile_text)

                lowered = profile_text.lower()
                if not profile["languages"]:
                    detected_languages: list[str] = []
                    if any(word in lowered for word in ["english", "inglés", "ingles"]):
                        detected_languages.append("english")
                    if any(word in lowered for word in ["spanish", "español", "espanol"]):
                        detected_languages.append("spanish")
                    profile["languages"] = detected_languages

                if not profile["target_seniority"]:
                    for candidate in ["intern", "trainee", "junior", "mid", "semi senior", "senior", "lead", "principal"]:
                        if candidate in lowered:
                            profile["target_seniority"] = candidate
                            break

            browser.close()
    except Exception:
        # Ante bloqueo temporal de LinkedIn, mantenemos fallback por .env.
        pass

    PROFILE_CACHE = profile
    return profile


def build_fit_analysis(
    corpus: str,
    target_role: str = "",
    include_terms: list[str] | None = None,
    exclude_terms: list[str] | None = None,
    remote_preference: str = "any",
    profile: dict | None = None,
) -> dict:
    normalized_corpus = corpus.lower()

    profile_data = profile or {
        "target_role": PROFILE_TARGET_ROLE,
        "target_seniority": PROFILE_TARGET_SENIORITY,
        "years_experience": PROFILE_YEARS_EXPERIENCE,
        "remote_preference": PROFILE_REMOTE_PREFERENCE,
        "required_skills": PROFILE_REQUIRED_SKILLS,
        "preferred_skills": PROFILE_PREFERRED_SKILLS,
        "excluded_terms": PROFILE_EXCLUDED_TERMS,
        "preferred_locations": PROFILE_PREFERRED_LOCATIONS,
        "languages": PROFILE_LANGUAGES,
    }

    profile_required_skills = [item.strip().lower() for item in profile_data.get("required_skills", []) if item]
    profile_preferred_skills = [item.strip().lower() for item in profile_data.get("preferred_skills", []) if item]
    profile_excluded_terms = [item.strip().lower() for item in profile_data.get("excluded_terms", []) if item]
    profile_preferred_locations = [item.strip().lower() for item in profile_data.get("preferred_locations", []) if item]
    profile_languages = [item.strip().lower() for item in profile_data.get("languages", []) if item]
    profile_target_role = str(profile_data.get("target_role", "")).strip()
    profile_target_seniority = str(profile_data.get("target_seniority", "")).strip().lower()
    profile_years_experience = max(0, int(profile_data.get("years_experience", 0) or 0))
    profile_remote_preference = str(profile_data.get("remote_preference", "any")).strip().lower()

    include_terms = [term.strip().lower() for term in (include_terms or []) if term and term.strip()]
    exclude_terms = [term.strip().lower() for term in (exclude_terms or []) if term and term.strip()]

    profile_include_terms = profile_required_skills + profile_preferred_skills
    profile_exclude_terms = profile_excluded_terms

    include_terms = list(dict.fromkeys(include_terms + profile_include_terms))
    exclude_terms = list(dict.fromkeys(exclude_terms + profile_exclude_terms))

    effective_remote_preference = remote_preference if remote_preference != "any" else profile_remote_preference
    if effective_remote_preference not in {"any", "remote", "onsite"}:
        effective_remote_preference = "any"

    effective_target_role = target_role.strip() or profile_target_role

    role_terms = [term.strip().lower() for term in re.split(r"[,;/|]", effective_target_role) if term.strip()]
    role_terms.extend(token for token in effective_target_role.lower().split() if len(token) > 2)
    role_terms = list(dict.fromkeys(role_terms))

    matched_include = [term for term in include_terms if term in normalized_corpus]
    missing_include = [term for term in include_terms if term not in normalized_corpus]
    matched_exclude = [term for term in exclude_terms if term in normalized_corpus]
    matched_role_terms = [term for term in role_terms if term in normalized_corpus]

    matched_required_skills = [term for term in profile_required_skills if term in normalized_corpus]
    missing_required_skills = [term for term in profile_required_skills if term not in normalized_corpus]
    matched_preferred_skills = [term for term in profile_preferred_skills if term in normalized_corpus]
    matched_locations = [term for term in profile_preferred_locations if term in normalized_corpus]

    language_mentions = {
        "english": {"english", "inglés", "ingles"},
        "spanish": {"spanish", "español", "espanol"},
    }
    mentioned_languages = [
        language
        for language, variants in language_mentions.items()
        if any(variant in normalized_corpus for variant in variants)
    ]
    language_match = any(language in profile_languages for language in mentioned_languages) if mentioned_languages else True

    remote_match = any(keyword in normalized_corpus for keyword in REMOTE_KEYWORDS)
    seniority = next((label for keyword, label in SENIORITY_KEYWORDS.items() if keyword in normalized_corpus), "No detectado")

    desired_seniority = profile_target_seniority
    seniority_gap_penalty = 0
    if desired_seniority in SENIORITY_ORDER and seniority.lower() in SENIORITY_ORDER:
        seniority_gap_penalty = abs(SENIORITY_ORDER[desired_seniority] - SENIORITY_ORDER[seniority.lower()]) * 6

    min_experience_detected = None
    experience_matches = re.findall(r"(\d{1,2})\s*\+?\s*(?:años|anos|years|yrs)", normalized_corpus)
    if experience_matches:
        min_experience_detected = max(int(value) for value in experience_matches)

    experience_penalty = 0
    if min_experience_detected is not None and profile_years_experience > 0:
        gap = min_experience_detected - profile_years_experience
        if gap > 0:
            experience_penalty = min(24, gap * 5)

    score = 50
    score += len(matched_include) * 12
    score += len(matched_role_terms) * 6
    score += len(matched_required_skills) * 14
    score += len(matched_preferred_skills) * 6
    score += len(matched_locations) * 5
    score -= len(matched_exclude) * 18
    score -= len(missing_required_skills) * 12
    score -= seniority_gap_penalty
    score -= experience_penalty

    if mentioned_languages and not language_match:
        score -= 10
    elif mentioned_languages and language_match:
        score += 4

    if effective_target_role and not matched_role_terms:
        score -= 8

    if effective_remote_preference == "remote" and not remote_match:
        score -= 18
    elif effective_remote_preference == "onsite" and remote_match:
        score -= 10

    if any(term in {"junior", "jr", "trainee", "intern"} for term in role_terms) and seniority in {"Senior", "Lead", "Principal"}:
        score -= 12

    score = max(0, min(100, score))

    if score >= 70 and not matched_exclude:
        verdict = "Encaja"
    elif score >= 45:
        verdict = "Revisar"
    else:
        verdict = "No conviene"

    reasons: list[str] = []

    if matched_include:
        reasons.append(f"Coincide con: {', '.join(matched_include)}.")
    if matched_role_terms:
        reasons.append(f"Aparece el rol objetivo o términos cercanos: {', '.join(matched_role_terms)}.")
    if matched_exclude:
        reasons.append(f"Se detectaron exclusiones: {', '.join(matched_exclude)}.")
    if matched_required_skills:
        reasons.append(f"Skills obligatorias detectadas: {', '.join(matched_required_skills)}.")
    if missing_required_skills:
        reasons.append(f"Faltan skills obligatorias: {', '.join(missing_required_skills)}.")
    if matched_locations:
        reasons.append(f"Ubicación alineada: {', '.join(matched_locations)}.")
    if min_experience_detected is not None and profile_years_experience > 0:
        if experience_penalty > 0:
            reasons.append(
                f"La vacante pide {min_experience_detected}+ años y tu perfil está en {profile_years_experience} años."
            )
        else:
            reasons.append(
                f"Experiencia alineada: vacante {min_experience_detected}+ años, perfil {profile_years_experience} años."
            )
    if mentioned_languages and not language_match:
        reasons.append("Idioma requerido no alineado con tu perfil.")
    elif mentioned_languages and language_match:
        reasons.append("Idioma requerido compatible con tu perfil.")

    if effective_remote_preference == "remote" and remote_match:
        reasons.append("La vacante menciona trabajo remoto.")
    elif effective_remote_preference == "remote" and not remote_match:
        reasons.append("No encontré señales claras de remoto.")
    elif effective_remote_preference == "onsite" and remote_match:
        reasons.append("La vacante parece híbrida o remota, no alineada con onsite.")

    if seniority != "No detectado":
        reasons.append(f"Nivel inferido: {seniority}.")

    if not reasons:
        reasons.append("No hay señales suficientes para tomar una decisión fuerte.")

    return {
        "score": score,
        "verdict": verdict,
        "remote_match": remote_match,
        "seniority": seniority,
        "matched_include": matched_include,
        "matched_exclude": matched_exclude,
        "missing_include": missing_include,
        "matched_required_skills": matched_required_skills,
        "missing_required_skills": missing_required_skills,
        "matched_preferred_skills": matched_preferred_skills,
        "matched_locations": matched_locations,
        "language_match": language_match,
        "required_experience_years": min_experience_detected,
        "profile_experience_years": profile_years_experience,
        "matched_role_terms": matched_role_terms,
        "reasons": reasons,
        "remote_preference": effective_remote_preference,
        "target_role": effective_target_role,
    }


def _clean_offer_title(text: str, href: str) -> str:
    if text:
        return text

    parsed = urlparse(href)
    slug = parsed.path.strip("/").split("/")[-1]
    slug = slug.replace("-", " ").replace("_", " ").strip()
    return slug.title() if slug else href


def extract_job_offers(
    html: str,
    page_url: str,
    target_role: str = "",
    include_terms: list[str] | None = None,
    exclude_terms: list[str] | None = None,
    remote_preference: str = "any",
    limit: int = 12,
    profile: dict | None = None,
) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    page_domain = urlparse(page_url).netloc
    seen_urls: set[str] = set()
    offers: list[dict] = []
    block_candidates: list[dict] = []

    def flush_block() -> None:
        nonlocal block_candidates

        if not block_candidates:
            return

        block_candidates.sort(key=lambda item: (-item["score"], item["title"].lower()))
        offers.append(block_candidates[0])
        block_candidates = []

    for anchor in soup.find_all("a", href=True):
        href = urljoin(page_url, anchor.get("href", ""))
        parsed_href = urlparse(href)

        if parsed_href.scheme not in {"http", "https"}:
            continue

        if href.rstrip("/") == page_url.rstrip("/"):
            continue

        text = anchor.get_text(" ", strip=True)
        normalized_text = text.lower().strip()
        normalized_href = href.lower()
        anchor_context = anchor.parent.get_text(" ", strip=True) if anchor.parent else text
        corpus = " ".join([text, anchor_context, href]).strip()
        corpus_lower = corpus.lower()

        if href in seen_urls:
            continue

        if normalized_text in JOB_NOISE_TEXT:
            continue

        if len(text) < 4 and not any(hint in normalized_href for hint in JOB_LINK_HINTS):
            continue

        if not text and not any(hint in normalized_href for hint in JOB_LINK_HINTS):
            continue

        if page_domain == parsed_href.netloc and not any(hint in normalized_href for hint in JOB_LINK_HINTS):
            if not any(keyword in corpus_lower for keyword in REMOTE_KEYWORDS) and not any(keyword in corpus_lower for keyword in SENIORITY_KEYWORDS):
                continue

        analysis = build_fit_analysis(
            corpus,
            target_role=target_role,
            include_terms=include_terms,
            exclude_terms=exclude_terms,
            remote_preference=remote_preference,
            profile=profile,
        )

        relevance_boost = 0
        if any(hint in normalized_href for hint in JOB_LINK_HINTS):
            relevance_boost += 8
        if len(text) >= 10:
            relevance_boost += 4
        if text and text.lower() not in JOB_NOISE_TEXT:
            relevance_boost += 2

        analysis["score"] = max(0, min(100, analysis["score"] + relevance_boost))

        if analysis["score"] < 25 and not any(keyword in corpus_lower for keyword in REMOTE_KEYWORDS):
            continue

        if analysis["score"] >= 70 and not analysis["matched_exclude"]:
            verdict = "Encaja"
        elif analysis["score"] >= 45:
            verdict = "Revisar"
        else:
            verdict = "No conviene"

        analysis["verdict"] = verdict

        if verdict == "Encaja":
            analysis["reasons"].insert(0, "Alta compatibilidad con tu búsqueda.")
        elif verdict == "Revisar":
            analysis["reasons"].insert(0, "Compatibilidad intermedia; conviene revisar el detalle.")
        else:
            analysis["reasons"].insert(0, "Baja compatibilidad con tu búsqueda.")

        block_candidates.append(
            {
                "title": _clean_offer_title(text, href),
                "url": href,
                "score": analysis["score"],
                "verdict": analysis["verdict"],
                "remote_match": analysis["remote_match"],
                "seniority": analysis["seniority"],
                "matched_include": analysis["matched_include"],
                "matched_exclude": analysis["matched_exclude"],
                "matched_role_terms": analysis["matched_role_terms"],
                "matched_required_skills": analysis["matched_required_skills"],
                "missing_required_skills": analysis["missing_required_skills"],
                "matched_preferred_skills": analysis["matched_preferred_skills"],
                "matched_locations": analysis["matched_locations"],
                "language_match": analysis["language_match"],
                "required_experience_years": analysis["required_experience_years"],
                "profile_experience_years": analysis["profile_experience_years"],
                "reasons": analysis["reasons"],
            }
        )
        seen_urls.add(href)

        if len(block_candidates) >= LINKEDIN_BLOCK_SIZE:
            flush_block()

    flush_block()

    offers.sort(key=lambda item: (-item["score"], item["title"].lower()))
    return offers[:limit]


def analyze_job_fit(
    data: dict,
    target_role: str = "",
    include_terms: list[str] | None = None,
    exclude_terms: list[str] | None = None,
    remote_preference: str = "any",
    profile: dict | None = None,
) -> dict:
    corpus = " ".join(
        [
            data.get("title", ""),
            " ".join(data.get("headings", [])),
            " ".join(data.get("paragraphs", [])),
            " ".join(link.get("text", "") for link in data.get("links", [])),
        ]
    )
    return build_fit_analysis(
        corpus,
        target_role=target_role,
        include_terms=include_terms,
        exclude_terms=exclude_terms,
        remote_preference=remote_preference,
        profile=profile,
    )


def is_linkedin_url(url: str) -> bool:
    return "linkedin.com" in urlparse(url).netloc.lower()

def parse_soup(soup: BeautifulSoup, url: str) -> dict:
    return {
        "url": url,
        "title": soup.title.string if soup.title else "",
        "headings": [h.get_text(strip=True) for h in soup.find_all(["h1","h2","h3"])],
        "paragraphs": [p.get_text(strip=True) for p in soup.find_all("p") if p.get_text(strip=True)],
        "links": [
            {"text": a.get_text(strip=True), "href": a.get("href","")}
            for a in soup.find_all("a", href=True)
        ][:50],
        "images": [img.get("src","") for img in soup.find_all("img") if img.get("src")][:20],
    }