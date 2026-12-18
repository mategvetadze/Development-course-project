"""Actual public source parsers; no model is needed to collect grounded evidence."""
from dataclasses import dataclass
from datetime import date, datetime, timezone
import html
import json
import re
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup

from app.contracts import Fact, Opportunity
from app.safe_fetch import FetchError, permitted_fetch, public_url

PARSING_VERSION = "connectors.v1"


def clean_text(value):
    value = str(value or "")
    text = BeautifulSoup(value, "html.parser").get_text(" ", strip=True) if "<" in value else value
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", "[contact removed]", text)
    text = re.sub(r"(?<!\w)(?:\+995[\s()-]*)?(?:\d[\s()-]*){9,}(?!\w)", "[contact removed]", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def full_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def category_from_title(title, fallback="job"):
    title = title.casefold()
    if any(word in title for word in ("hackathon", "ჰაკათონ")):
        return "hackathon"
    if any(word in title for word in ("course", "კურსი", "კურსზე", "ტრენინგ")):
        return "course"
    if any(word in title for word in ("intern", "სტაჟ")):
        return "internship"
    return fallback


@dataclass
class Listing:
    external_id: str
    url: str
    text: str
    data: Opportunity
    structured: bool = False
    canonical_url: str | None = None


def verified_application_url(urls):
    for url in urls:
        host = urlsplit(url).hostname
        if host == "jsc-bank-of-georgia.hirehive.com" and len(urlsplit(url).path) > 5:
            return public_url(url)
        if host == "jobs.smartrecruiters.com" and re.search(r"/TBCBANK/\d+", urlsplit(url).path):
            return public_url(url)
    return None


def grounded(data, evidence_id="page"):
    """Every extracted non-description fact keeps a source quote/value."""
    for field, value in data.model_dump(mode="json").items():
        if value is not None and value not in ([], {}, "", "unknown") and field not in ("schema_version", "facts", "review_flags", "description"):
            data.facts[field] = Fact(value=str(value)[:500], evidence_id=evidence_id, quote=str(value)[:800])
    return data


def jobs_detail(url, text):
    soup = BeautifulSoup(text, "html.parser")
    job = soup.select_one("#job")
    if not job:
        raise FetchError("jobs_detail_parser_changed")
    titles = [x.get_text(" ", strip=True) for x in job.select(".dtitle")]
    if len(titles) < 3:
        raise FetchError("jobs_detail_missing_facts")
    title = re.sub(r"^(Ad title|დასახელება)\s*:\s*", "", titles[0], flags=re.I)
    organization = re.sub(r"^(Provided By|მომწოდებელი|კომპანია)\s*:\s*", "", titles[1], flags=re.I)
    dates = titles[2]
    deadline_raw = re.split(r"Deadline\s*:|ბოლო ვადა\s*:", dates, flags=re.I)[-1].strip() if re.search(r"Deadline|ბოლო ვადა", dates, re.I) else None
    body = max(job.find_all("td"), key=lambda node: len(node.get_text()), default=job)
    content = clean_text(body.get_text(" ", strip=True))[:12000]
    data = Opportunity(category=category_from_title(title), title=title[:300], organization=organization[:200], description=content,
                       deadline_raw=deadline_raw, deadline=full_date(deadline_raw), deadline_precision="day" if full_date(deadline_raw) else "month_day" if deadline_raw and re.search(r"\d", deadline_raw) else "unknown",
                       review_flags=["eligibility_unknown", "deadline_requires_year"] if not full_date(deadline_raw) else ["eligibility_unknown"])
    # jobs.ge omits the year in visible dates. Never derive it from today's date.
    return Listing(parse_qs(urlsplit(url).query).get("id", [url])[0], url, content, grounded(data),
                   canonical_url=verified_application_url([urljoin(url, a["href"]) for a in job.select("a[href]")]))


def _hr_announcement(soup):
    for script in soup.find_all("script", type="application/json"):
        try:
            payload = json.loads(script.get_text())
        except ValueError:
            continue
        for value in payload.values() if isinstance(payload, dict) else []:
            if isinstance(value, dict):
                data = value.get("b", {}).get("data", {}) if isinstance(value.get("b"), dict) else {}
                if isinstance(data, dict) and isinstance(data.get("announcement"), dict):
                    return data["announcement"]
    raise FetchError("hr_detail_parser_changed")


def hr_detail(url, text):
    payload = _hr_announcement(BeautifulSoup(text, "html.parser"))
    content = clean_text(payload.get("description"))[:12000]
    if not content or not payload.get("title"):
        raise FetchError("hr_detail_missing_content")
    requirement = payload.get("announcementRequirements") or {}
    industries = requirement.get("industryList") or []
    deadline = full_date(payload.get("deadlineDate"))
    # A false isSuitableForStudent checkbox means unspecified, not prohibited.
    data = Opportunity(category=category_from_title(payload["title"]), title=payload["title"][:300],
        organization=payload.get("customerName"), description=content,
        city=", ".join(payload.get("addresses") or [])[:120] or None,
        workplace="remote" if payload.get("isWorkFromHome") is True else "onsite" if payload.get("employmentFormTypeName") == "ოფისიდან/სამუშაო ადგილიდან" else "unknown",
        field=industries[0].get("name") if industries else None, schedule=requirement.get("workScheduleName"),
        languages=payload.get("languages") or [], student_eligibility="eligible" if payload.get("isSuitableForStudent") is True else "unknown",
        experience_years=payload.get("workExperienceFrom"), published_date=full_date(payload.get("publishDate")),
        deadline=deadline, deadline_raw=payload.get("deadlineDate"), deadline_precision="day" if deadline else "unknown",
        salary_min_gel=int(payload["salaryFrom"]) if payload.get("showSalary") and payload.get("salaryFrom") is not None else None,
        salary=str(payload["salaryFrom"]) + " GEL" if payload.get("showSalary") and payload.get("salaryFrom") is not None else None)
    return Listing(str(payload["announcementId"]), url, content, grounded(data, "hr.announcement"), structured=True,
                   canonical_url=verified_application_url([(payload.get("applicationDetails") or {}).get("applicationUrl") or ""]))


def structured_listing(url, text):
    soup = BeautifulSoup(text, "html.parser")
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            payload = json.loads(script.get_text())
        except ValueError:
            continue
        nodes = payload if isinstance(payload, list) else payload.get("@graph", [payload]) if isinstance(payload, dict) else []
        for item in nodes:
            if not isinstance(item, dict) or item.get("@type") not in ("JobPosting", "Course", "EducationEvent", "Event"):
                continue
            kind = item["@type"]
            title = clean_text(item.get("title") or item.get("name"))
            organization = item.get("hiringOrganization") or item.get("provider") or item.get("organizer") or {}
            if isinstance(organization, list):
                organization = organization[0] if organization else {}
            content = clean_text(item.get("description"))
            if len(content) < 20 or not title:
                continue
            deadline = full_date(item.get("validThrough") or item.get("registrationDeadline"))
            data = Opportunity(category="course" if kind == "Course" else category_from_title(title, "hackathon" if kind in ("Event", "EducationEvent") else "job"),
                               title=title[:300], organization=clean_text(organization.get("name")) or None, description=content[:12000],
                               published_date=full_date(item.get("datePosted")), deadline=deadline,
                               deadline_raw=str(item.get("validThrough") or item.get("registrationDeadline") or "") or None,
                               deadline_precision="day" if deadline else "unknown", start_date=full_date(item.get("startDate")), event_end_date=full_date(item.get("endDate")))
            return Listing(str(item.get("identifier", {}).get("value", url)) if isinstance(item.get("identifier"), dict) else url, url, content[:20000], grounded(data, "jsonld"), structured=True)
    raise FetchError("structured_data_unavailable")


def wordpress_post(payload, category, provider):
    title = clean_text(payload.get("title", {}).get("rendered"))
    content = clean_text(payload.get("content", {}).get("rendered"))
    if len(content) < 30 or not title:
        raise FetchError("wordpress_empty_post")
    kind = category_from_title(title, category)
    data = Opportunity(category=kind, title=title[:300], organization=provider,
                       description=content[:12000], published_date=full_date(payload.get("date")),
                       review_flags=["registration_status_requires_review", "deadline_unknown"])
    return Listing(str(payload["id"]), payload["link"], content[:20000], grounded(data, "wp.post"))


def bank_public_pages(source, limit):
    """Permitted public ATS pages when crawler access to API paths is denied."""
    kind, hosts = source["connector"], source["allowed_hosts"]
    index = "https://careers.smartrecruiters.com/TBCBANK/" if kind == "tbc" else "https://jsc-bank-of-georgia.hirehive.com/"
    response = permitted_fetch(index, hosts)
    soup = BeautifulSoup(response.text, "html.parser")
    links = []
    for anchor in soup.select("a[href]"):
        url = urljoin(response.url, anchor["href"])
        path = urlsplit(url).path
        if kind == "tbc" and urlsplit(url).hostname == "jobs.smartrecruiters.com" and re.search(r"^/TBCBANK/\d+", path):
            links.append(url)
        elif kind == "bog" and urlsplit(url).hostname == "jsc-bank-of-georgia.hirehive.com" and re.search(r"-[a-zA-Z0-9]{5,}$", path):
            links.append(url)
    links = list(dict.fromkeys(links))
    if not links:
        raise FetchError("official_ats_index_parser_changed")
    offset = (source.get("cursor") or {}).get("html_offset", 0)
    if offset >= len(links):
        offset = 0
    listings = []
    for url in links[offset:offset + limit]:
        detail = permitted_fetch(url, hosts)
        try:
            listing = structured_listing(detail.url, detail.text)
        except FetchError:
            if kind != "tbc":
                raise
            parsed = BeautifulSoup(detail.text, "html.parser")
            title = parsed.select_one("h1.job-title[itemprop=title]")
            sections = parsed.select("section.job-section")
            if not title or not sections:
                raise FetchError("smartrecruiters_detail_parser_changed")
            content = clean_text(" ".join(section.get_text(" ", strip=True) for section in sections))
            name = title.get_text(" ", strip=True)
            data = Opportunity(category=category_from_title(name), title=name[:300], organization="თიბისი",
                description=content[:12000], review_flags=["deadline_unknown", "eligibility_unknown"])
            listing = Listing(urlsplit(detail.url).path.split("/")[-1], detail.url, content[:20000], grounded(data, "smartrecruiters.html"))
        listing.structured = True
        # Verified ATS page organization supersedes a job-board display label.
        listings.append(listing)
    return listings, {"html_offset": offset + limit if offset + limit < len(links) else 0}, response, True


def bank_collect(source, limit):
    """Official career-page APIs, verified via the employers' own outbound links."""
    kind, hosts = source["connector"], source["allowed_hosts"]
    cursor = source.get("cursor") or {}
    listings = []
    if kind == "tbc":
        offset = cursor.get("offset", 0)
        response = permitted_fetch(f"https://api.smartrecruiters.com/v1/companies/TBCBANK/postings?limit={limit}&offset={offset}", hosts)
        try:
            payload = json.loads(response.text)
            posts = payload["content"]
        except (ValueError, KeyError, TypeError):
            raise FetchError("tbc_api_schema_changed") from None
        for post in posts:
            detail_url = f"https://api.smartrecruiters.com/v1/companies/TBCBANK/postings/{post['id']}"
            detail = json.loads(permitted_fetch(detail_url, hosts).text)
            sections = detail.get("jobAd", {}).get("sections", {})
            content = clean_text(" ".join(str(section.get("text", "")) for section in sections.values() if isinstance(section, dict)))
            if len(content) < 30:
                raise FetchError("tbc_empty_detail")
            location = detail.get("location") or {}
            title = detail["name"]
            # SmartRecruiters does not guarantee a closing date. Do not guess it.
            data = Opportunity(category=category_from_title(title), title=title[:300], organization="თიბისი",
                city=location.get("city"), workplace="remote" if location.get("remote") else "hybrid" if location.get("hybrid") else "unknown",
                field=(detail.get("function") or {}).get("label"), schedule=(detail.get("typeOfEmployment") or {}).get("label"),
                published_date=full_date(detail.get("releasedDate")), description=content[:12000], review_flags=["deadline_unknown", "eligibility_unknown"])
            url = public_url(detail.get("postingUrl") or f"https://jobs.smartrecruiters.com/TBCBANK/{post['id']}", hosts)
            listings.append(Listing(str(post["id"]), url, content[:20000], grounded(data, "smartrecruiters.posting"), structured=True))
        total = int(payload.get("totalFound", 0))
        continuation = {"offset": offset + len(posts) if offset + len(posts) < total else 0}
    else:
        page = cursor.get("page", 1)
        response = permitted_fetch(f"https://bankofgeorgia.ge/api/bog-r/retail/hr-jobs/get-jobs?category=&city=&search=&pageSize={limit}&currentPage={page}", hosts)
        try:
            payload = json.loads(response.text)["data"]
            posts = payload["jobs"]
        except (ValueError, KeyError, TypeError):
            raise FetchError("bog_api_schema_changed") from None
        for post in posts:
            url = public_url(post["hostedUrl"], hosts)
            detail = permitted_fetch(url, hosts)
            soup = BeautifulSoup(detail.text, "html.parser")
            # HireHive's actual job detail must load before using its API facts.
            body = soup.select_one(".job-description") or soup.select_one("main") or soup
            if post["title"].casefold() not in soup.get_text(" ", strip=True).casefold():
                raise FetchError("bog_detail_title_mismatch")
            content = clean_text(post.get("description", {}).get("html", ""))
            if len(content) < 30:
                raise FetchError("bog_empty_detail")
            data = Opportunity(category=category_from_title(post["title"]), title=post["title"][:300], organization="საქართველოს ბანკი",
                city=post.get("location"), field=post.get("category"), schedule=(post.get("type") or {}).get("name"),
                experience=None if (post.get("experience") or {}).get("type") == "NA" else (post.get("experience") or {}).get("name"),
                published_date=datetime.fromtimestamp(post["publishedDate"], timezone.utc).date() if post.get("publishedDate") else None,
                description=content[:12000], review_flags=["deadline_unknown", "eligibility_unknown"])
            listings.append(Listing(str(post["id"]), url, content[:20000], grounded(data, "bog.hr-jobs"), structured=True))
        total = int(payload.get("totalCount", 0))
        continuation = {"page": page + 1 if page * limit < total else 1}
    if not listings:
        raise FetchError(f"{kind}_empty_api_page")
    return listings, continuation, response, True


def collect(source, limit=10):
    """Return bounded listings plus durable continuation. Never pretend an empty parse succeeded."""
    hosts = source["allowed_hosts"]
    kind = source["connector"]
    cursor = source.get("cursor") or {}
    if kind == "manual":
        raise FetchError("authorized_import_only", 86400)
    if kind in ("tbc", "bog"):
        try:
            return bank_collect(source, limit)
        except FetchError as error:
            if error.category != "robots_disallowed":
                raise
            # Respect API robots policy; use the independently permitted public
            # career pages linked by the employer, never a blocked API bypass.
            return bank_public_pages(source, limit)
    url = source["url"]
    if kind == "wordpress":
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        query.update(page=[str(cursor.get("page", 1))], per_page=[str(limit)])
        page_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query, doseq=True), ""))
        response = permitted_fetch(page_url, hosts)
        try:
            posts = json.loads(response.text)
        except ValueError:
            raise FetchError("wordpress_invalid_json") from None
        if not isinstance(posts, list) or not posts:
            raise FetchError("wordpress_empty_page")
        listings = [wordpress_post(p, source["categories"][0], source["name"]) for p in posts]
        total_pages = int(response.headers.get("x-wp-totalpages", "1"))
        next_page = cursor.get("page", 1) + 1 if cursor.get("page", 1) < min(5, total_pages) else 1
        return listings, {"page": next_page}, response, False
    # An unchanged index does not establish that individual descriptions are
    # unchanged. Revisit a bounded rotating detail batch on every scan.
    response = permitted_fetch(url, hosts)
    if response.status == 304:
        return [], cursor, response, True
    soup = BeautifulSoup(response.text, "html.parser")
    candidates = []
    for anchor in soup.find_all("a", href=True):
        link = urljoin(response.url, anchor["href"])
        parsed = urlsplit(link)
        if kind == "jobs" and parse_qs(parsed.query).get("view") == ["jobs"] and parse_qs(parsed.query).get("id"):
            candidates.append(link.replace("&amp;", "&"))
        elif kind == "hr" and re.search(r"/announcement/\d+/", parsed.path):
            candidates.append(link)
        elif kind in ("tbc", "bog", "provider") and re.search(r"vacanc(?:y|ies)/.+|career/.+/\d+|/jobs?/\d+|/courses?/[^/]+", parsed.path):
            candidates.append(link)
    candidates = list(dict.fromkeys(public_url(link, hosts) for link in candidates))
    if not candidates:
        raise FetchError("javascript_or_parser_unsupported" if kind in ("tbc", "bog") else "listing_index_parser_changed")
    offset = cursor.get("offset", 0)
    if offset >= len(candidates):
        offset = 0
    listings, failures = [], 0
    for link in candidates[offset:offset + limit]:
        try:
            detail = permitted_fetch(link, hosts)
            parser = jobs_detail if kind == "jobs" else hr_detail if kind == "hr" else structured_listing
            listings.append(parser(detail.url, detail.text))
        except FetchError:
            failures += 1
    if not listings:
        raise FetchError("all_details_failed")
    next_offset = offset + limit if offset + limit < len(candidates) else 0
    return listings, {"offset": next_offset}, response, failures == 0
