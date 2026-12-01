"""v1.4 AdSense readiness: friendly 404, no ads on utility screens, no thin or duplicate blog content,
real trust pages, affiliate disclosure, substantive tool pages."""
import re

import server
from blog_data import BLOG_ARTICLES, BLOG_CATEGORIES
from blog_redirects import REMOVED_ARTICLE_REDIRECTS
from conftest import sitemap_paths

HTML = {"accept": "text/html"}
ADSENSE_JS = "adsbygoogle.js"

# The 15 hand-written originals + 2 rewritten guides (HEIC, Compress PDF) + 4 added in v1.4.4.
KEPT_ARTICLES = {
    "how-to-convert-pdf-to-word", "why-pdf-to-word-loses-formatting", "how-to-convert-pdf-to-word-google-docs",
    "how-to-extract-text-from-pdf", "how-to-convert-word-to-pdf", "how-to-convert-csv-to-excel",
    "how-to-compress-pdf-files", "what-is-webp-why-use-it", "jpg-vs-png-vs-webp-guide",
    "how-to-convert-png-to-jpg", "how-to-compress-jpg-images", "how-to-resize-images-online",
    "how-to-convert-heic-to-jpg", "how-to-extract-audio-from-mp4", "how-to-convert-wav-to-mp3",
    "how-to-convert-avi-to-mp4", "is-it-safe-to-convert-files-online",
    # v1.4.4: guides for tools that had none
    "how-to-merge-pdf-files", "how-to-remove-image-background", "how-to-make-a-gif-from-video",
    "how-to-create-a-qr-code",
    # v1.5: free-tools explainer
    "free-pdf-tools-no-subscription",
    "how-to-sign-a-pdf", "how-to-password-protect-a-pdf", "how-to-split-a-pdf",
}


def main_text(html: str) -> str:
    m = re.search(r"(?is)<main[^>]*>(.*)</main>", html)
    body = m.group(1) if m else html
    body = re.sub(r"(?is)<(script|style|svg)[^>]*>.*?</\1>", " ", body)
    return re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", body)).strip()


def word_count(html: str) -> int:
    return len(main_text(html).split())


# ---------------- 404 + utility screens ----------------

def test_unknown_page_is_friendly_404_not_500(client):
    r = client.get("/this-page-does-not-exist", headers=HTML)
    assert r.status_code == 404
    assert "Page not found" in r.text
    assert '<meta name="robots" content="noindex, nofollow">' in r.text
    assert 'href="/#tools"' in r.text and 'href="/blog"' in r.text


def test_unknown_blog_article_is_friendly_404(client):
    r = client.get("/blog/no-such-article-here", headers=HTML)
    assert r.status_code == 404
    assert "Page not found" in r.text


def test_no_adsense_on_screens_without_publisher_content(client):
    r = client.get("/this-page-does-not-exist", headers=HTML)
    assert ADSENSE_JS not in r.text
    assert ADSENSE_JS in client.get("/").text


# ---------------- Blog pruning: thin, near-duplicate articles removed ----------------

def blog_links(text: str) -> set:
    return set(re.findall(r"/blog/([a-z0-9-]+)", text))


def test_blog_lists_exactly_the_hand_written_guides():
    assert set(BLOG_ARTICLES) == KEPT_ARTICLES


def test_blog_categories_list_every_live_article_once():
    listed = [s for _, slugs in BLOG_CATEGORIES for s in slugs]
    assert sorted(listed) == sorted(BLOG_ARTICLES)
    assert all(slugs for _, slugs in BLOG_CATEGORIES)


def test_removed_articles_redirect_permanently_to_a_live_page(client):
    assert len(REMOVED_ARTICLE_REDIRECTS) == 131  # 2 slugs reused by real v1.4.4 guides
    assert not set(REMOVED_ARTICLE_REDIRECTS) & set(BLOG_ARTICLES)
    for slug, target in REMOVED_ARTICLE_REDIRECTS.items():
        r = client.get(f"/blog/{slug}", headers=HTML)
        assert r.status_code == 301, slug
        assert r.headers["location"] == server.SITE_URL + target, slug
        assert client.get(target, headers=HTML).status_code == 200, (slug, target)


def test_sitemap_lists_only_live_pages(client):
    pages = sitemap_paths(client)
    assert len(pages) == 1 + len(server.TOOLS_CONFIG) + len(server.LEGAL_PAGES) + 1 + len(KEPT_ARTICLES)
    assert {p[len("/blog/"):] for p in pages if p.startswith("/blog/")} == KEPT_ARTICLES


def test_no_page_links_to_a_removed_article(client):
    for p in sitemap_paths(client) + ["/llms.txt"]:
        assert not blog_links(client.get(p).text) & set(REMOVED_ARTICLE_REDIRECTS), p


def test_llms_txt_lists_every_live_article(client):
    llms = client.get("/llms.txt").text
    for slug in BLOG_ARTICLES:
        assert f"{server.SITE_URL}/blog/{slug})" in llms, slug
    assert f"{len(BLOG_ARTICLES)} in-depth" in llms


# ---------------- Affiliate disclosure (Amazon Operating Agreement + FTC) ----------------

AMAZON_DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases"


def test_amazon_disclosure_in_footer_of_every_page(client):
    for p in sitemap_paths(client):
        assert AMAZON_DISCLOSURE in client.get(p).text, p


def test_articles_disclose_right_next_to_affiliate_links(client):
    with_links = [s for s, a in BLOG_ARTICLES.items() if any(b["type"] == "affiliate" for b in a["content_blocks"])]
    assert with_links
    for slug in with_links:
        assert AMAZON_DISCLOSURE in main_text(client.get(f"/blog/{slug}").text), slug


# ---------------- Trust pages: who runs the site, how to reach them, how data is handled ----------------

def test_about_page_says_who_runs_the_site_and_how_it_works(client):
    html = client.get("/about").text
    text = main_text(html)
    assert word_count(html) >= 350
    for phrase in ("Omy Grace", "Florida", "LibreOffice", "FFmpeg", "1 hour", "advertising"):
        assert phrase in text, phrase
    assert 'href="/contact"' in html


def test_contact_page_has_a_real_address_and_guidance(client):
    html = client.get("/contact").text
    assert word_count(html) >= 150
    assert 'href="mailto:support@purefileconverter.com"' in html
    assert "cleanfileconverter" not in html


def test_privacy_policy_covers_files_cookies_ads_and_affiliates(client):
    html = client.get("/privacy").text
    text = main_text(html)
    assert len(text.split()) >= 700
    for phrase in ("Third-party vendors, including Google, use cookies to serve ads",
                   "Google's use of advertising cookies enables it and its partners",
                   "Google Analytics", AMAZON_DISCLOSURE, "1 hour", "in your browser",
                   "support@purefileconverter.com", server.LEGAL_UPDATED):
        assert phrase in text, phrase
    for url in ("https://adssettings.google.com", "https://www.aboutads.info",
                "https://policies.google.com/technologies/partner-sites"):
        assert f'href="{url}' in html, url


def test_terms_are_substantive(client):
    text = main_text(client.get("/terms").text)
    assert len(text.split()) >= 450
    for phrase in ("rights", "1 hour", "Florida", "support@purefileconverter.com", server.LEGAL_UPDATED):
        assert phrase in text, phrase


def test_no_page_claims_to_be_ad_free(client):
    for p in sitemap_paths(client) + ["/llms.txt"]:
        low = main_text(client.get(p).text).lower()
        for claim in ("ad-free", "no ads", "zero ads", "without ads"):
            assert claim not in low, (p, claim)


# ---------------- Tool pages: substantial, unique, tool-specific help ----------------

def shingles(text: str, k: int = 5) -> set:
    w = re.findall(r"[a-z0-9']+", text.lower())
    return {" ".join(w[i:i + k]) for i in range(len(w) - k + 1)}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def test_every_tool_has_a_written_guide():
    from tool_content import TOOL_GUIDES
    assert set(TOOL_GUIDES) == set(server.TOOLS_CONFIG)
    for slug, g in TOOL_GUIDES.items():
        assert len(g["steps"]) >= 3, slug
        assert len(" ".join(g["body"]).split()) >= 170, slug


def test_tool_guides_are_not_templated():
    from tool_content import TOOL_GUIDES
    sh = {s: shingles(" ".join(g["body"] + g["steps"])) for s, g in TOOL_GUIDES.items()}
    slugs = sorted(sh)
    for i, a in enumerate(slugs):
        for b in slugs[i + 1:]:
            assert jaccard(sh[a], sh[b]) < 0.10, (a, b)


def test_tool_pages_render_guide_and_have_substantial_text(client):
    for slug, tool in server.TOOLS_CONFIG.items():
        html = client.get(f"/{slug}").text
        assert f"How to use the {tool['title']} tool" in html, slug
        assert word_count(html) >= 450, (slug, word_count(html))


def test_tool_pages_link_their_in_depth_guide(client):
    from tool_content import TOOL_GUIDES
    linked = {s: g["article"] for s, g in TOOL_GUIDES.items() if g.get("article")}
    assert len(linked) >= 11
    for slug, article in linked.items():
        assert article in BLOG_ARTICLES, (slug, article)
        assert f'href="/blog/{article}"' in client.get(f"/{slug}").text, slug


# ---------------- Claims on the page match what the converter really does ----------------

def _audio_codec_of(data: bytes, suffix: str) -> str:
    import os
    import subprocess
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(data)
    try:
        err = subprocess.run([server.FFMPEG_PATH, "-hide_banner", "-i", f.name], capture_output=True, text=True).stderr
    finally:
        os.remove(f.name)
    m = re.search(r"Audio: (\w+)", err)
    return m.group(1) if m else ""


def _make_media(args: list, suffix: str) -> bytes:
    import os
    import subprocess
    import tempfile
    out = tempfile.NamedTemporaryFile(suffix=suffix, delete=False).name
    try:
        subprocess.run([server.FFMPEG_PATH, "-hide_banner", "-loglevel", "error", "-y", *args, out], check=True)
        return open(out, "rb").read()
    finally:
        os.remove(out)


def test_video_outputs_use_aac_audio_as_the_pages_say(client):
    avi = _make_media(["-f", "lavfi", "-i", "testsrc=duration=2:size=160x120:rate=10", "-f", "lavfi", "-i",
                       "sine=duration=2", "-c:v", "mpeg4", "-c:a", "libmp3lame", "-shortest"], ".avi")
    mp3 = _make_media(["-f", "lavfi", "-i", "sine=duration=2", "-c:a", "libmp3lame"], ".mp3")
    for endpoint, name, data in (("avi-to-mp4", "clip.avi", avi), ("mp3-to-mp4", "song.mp3", mp3)):
        r = client.post(f"/api/convert/{endpoint}", files={"file": (name, data)})
        assert r.status_code == 200, r.text
        out = client.get(f"/api/download/{r.json()['file_id']}").content
        assert _audio_codec_of(out, ".mp4") == "aac", endpoint


# ---------------- Blog articles: substantial, original, honest ----------------

ARTICLE_TOOLS = {
    "how-to-convert-pdf-to-word": "/pdf-to-word", "why-pdf-to-word-loses-formatting": "/pdf-to-word",
    "how-to-convert-pdf-to-word-google-docs": "/pdf-to-word", "how-to-extract-text-from-pdf": "/pdf-to-word",
    "how-to-convert-word-to-pdf": "/word-to-pdf", "how-to-convert-csv-to-excel": "/csv-to-excel",
    "how-to-compress-pdf-files": "/compress-pdf", "what-is-webp-why-use-it": "/image-converter",
    "jpg-vs-png-vs-webp-guide": "/image-converter", "how-to-convert-png-to-jpg": "/image-converter",
    "how-to-compress-jpg-images": "/compress-image", "how-to-resize-images-online": "/image-resizer",
    "how-to-convert-heic-to-jpg": "/heic-to-jpg", "how-to-extract-audio-from-mp4": "/mp4-to-mp3",
    "how-to-convert-wav-to-mp3": "/wav-to-mp3", "how-to-convert-avi-to-mp4": "/avi-to-mp4",
    "is-it-safe-to-convert-files-online": "/",
    "how-to-merge-pdf-files": "/merge-pdf", "how-to-remove-image-background": "/remove-background",
    "how-to-make-a-gif-from-video": "/mp4-to-gif", "how-to-create-a-qr-code": "/qr-code-generator",
    "free-pdf-tools-no-subscription": "/merge-pdf",
    "how-to-sign-a-pdf": "/sign-pdf", "how-to-password-protect-a-pdf": "/protect-pdf",
    "how-to-split-a-pdf": "/split-pdf",
}


def article_prose(a: dict) -> str:
    parts = []
    for b in a["content_blocks"]:
        if b["type"] in ("paragraph", "callout"):
            parts.append(b["text"])
        elif b["type"] in ("list", "ordered"):
            parts.extend(b["entries"])
    return " ".join(parts)


def article_schema(html: str) -> dict:
    import json
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    return next(d for d in (json.loads(b.replace("<\\/", "</")) for b in blocks) if d.get("@type") == "Article")


def test_every_article_has_at_least_800_words_of_real_writing():
    for slug, a in BLOG_ARTICLES.items():
        n = len(article_prose(a).split())
        assert n >= 800, (slug, n)


def test_articles_do_not_share_templated_text():
    sh = {s: shingles(article_prose(a)) for s, a in BLOG_ARTICLES.items()}
    slugs = sorted(sh)
    for i, x in enumerate(slugs):
        for y in slugs[i + 1:]:
            assert jaccard(sh[x], sh[y]) < 0.05, (x, y)


def test_old_template_boilerplate_is_gone(client):
    banned = ("makes it fast, free and simple", "is a task people run into constantly",
              "Getting it right saves time", "Compress large files first if you hit an upload limit", "We tested")
    for slug in BLOG_ARTICLES:
        text = main_text(client.get(f"/blog/{slug}").text)
        for phrase in banned:
            assert phrase not in text, (slug, phrase)


def test_article_ctas_open_a_tool_that_accepts_that_file_type():
    assert {s: a["tool_link"] for s, a in BLOG_ARTICLES.items()} == ARTICLE_TOOLS


def test_affiliate_boxes_stay_a_minor_part_of_the_blog():
    counts = [sum(b["type"] == "affiliate" for b in a["content_blocks"]) for a in BLOG_ARTICLES.values()]
    assert max(counts) <= 1 and sum(counts) <= len(BLOG_ARTICLES) // 2


def test_articles_show_author_and_real_dates(client):
    for slug, a in BLOG_ARTICLES.items():
        html = client.get(f"/blog/{slug}").text
        assert 'By <a href="/about">Omy Grace</a>' in html, slug
        art = article_schema(html)
        assert art["author"] == {"@type": "Person", "name": "Omy Grace", "url": server.SITE_URL + "/about"}, slug
        assert (art["datePublished"], art["dateModified"]) == (a["date_published"], a["date_modified"]), slug
        assert art["image"].startswith(server.SITE_URL + "/static/"), slug


def test_removed_article_redirects_stay_on_this_site():
    for slug, target in REMOVED_ARTICLE_REDIRECTS.items():
        assert target.startswith("/") and not target.startswith("//") and "\\" not in target, (slug, target)


def test_homepage_explains_the_service_and_links_the_guides(client):
    html = client.get("/").text
    main_html = re.search(r"(?is)<main[^>]*>(.*)</main>", html).group(1)
    assert word_count(html) >= 500, word_count(html)
    assert "How PureFileConverter works" in main_html
    assert 'href="/about"' in main_html
    linked = blog_links(main_html) & set(BLOG_ARTICLES)
    assert len(linked) >= 6, linked


# ---------------- v1.4.2 Hardening: Consent Mode v2, Null-Safety, Accessibility, Schema ----------------

def test_non_api_404_returns_html_error_page_even_with_wildcard_accept(client):
    for accept in ("*/*", "text/html, application/json;q=0.9"):
        r = client.get("/nonexistent-page-check", headers={"accept": accept})
        assert r.status_code == 404
        assert "text/html" in r.headers.get("content-type", "")
        assert '<meta name="robots" content="noindex, nofollow">' in r.text
        assert ADSENSE_JS not in r.text
    # Explicit JSON request still gets JSON
    rj = client.get("/nonexistent-page-check", headers={"accept": "application/json"})
    assert rj.status_code == 404
    assert "application/json" in rj.headers.get("content-type", "")


def test_download_page_without_query_params_returns_friendly_404_not_422(client):
    for url in ("/download-page", "/download-page?file_id=", "/download-page?file_id=invalid",
                "/api/download/00000000000000000000000000000000.pdf"):
        r = client.get(url, headers={"accept": "*/*"})
        assert r.status_code == 404, (url, r.status_code)
        assert "Page not found" in r.text
        assert '<meta name="robots" content="noindex, nofollow">' in r.text
        assert ADSENSE_JS not in r.text
    rj = client.get("/api/download/00000000000000000000000000000000.pdf", headers={"accept": "application/json"})
    assert rj.status_code == 404 and "application/json" in rj.headers.get("content-type", "")


def test_google_consent_mode_v2_scoped_to_eea_uk_ch(client):
    html = client.get("/").text
    assert "gtag('consent', 'default'" in html
    for key in ("'ad_storage': 'denied'", "'ad_user_data': 'denied'",
                "'ad_personalization': 'denied'", "'analytics_storage': 'denied'"):
        assert key in html, key
    for code in ("'DE'", "'FR'", "'GB'", "'CH'", "'IE'", "'ES'"):
        assert code in html, code
    assert html.index("gtag('consent', 'default'") < html.index("gtag('js', new Date())")


def test_tool_pages_have_keyboard_accessible_dropzone_and_explicit_labels(client):
    for slug, tool in server.TOOLS_CONFIG.items():
        html = client.get(f"/{slug}").text
        if tool.get("client_side") != "qr":
            assert 'id="dropzone"' in html and 'role="button"' in html and 'tabindex="0"' in html, slug
        for label_tag in re.findall(r"<label\b[^>]*>", html):
            assert 'for="' in label_tag, (slug, label_tag)


def test_organization_and_article_schema_use_square_512_logo(client):
    import json
    home_blocks = [json.loads(b.replace("<\\/", "</"))
                   for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', client.get("/").text, re.S)]
    org = next(b for b in home_blocks if b.get("@type") == "Organization")
    assert org["logo"] == {
        "@type": "ImageObject",
        "url": server.SITE_URL + "/static/logo-512.svg",
        "width": 512,
        "height": 512,
    }
    art = article_schema(client.get("/blog/how-to-convert-pdf-to-word").text)
    assert art["publisher"]["logo"] == {
        "@type": "ImageObject",
        "url": server.SITE_URL + "/static/logo-512.svg",
        "width": 512,
        "height": 512,
    }
    assert client.get("/static/logo-512.svg").status_code == 200


def test_homepage_has_accessible_tool_search_matching_search_action(client):
    html = client.get("/").text
    assert 'role="search"' in html
    assert 'id="toolSearch"' in html and 'name="q"' in html
    assert 'for="toolSearch"' in html
    assert "URLSearchParams(window.location.search)" in html


# ---------------- v1.4.3 Security Hardening, WCAG 1.4.3/2.5.3, DevTools & Dockerfile ----------------

def test_wcag_143_no_low_contrast_text_gray_400_on_any_page(client):
    for p in sitemap_paths(client):
        html = client.get(p).text
        for tag in re.findall(r"<([a-z0-9]+)\b[^>]*class=\"[^\"]*text-gray-400[^\"]*\"[^>]*>", html):
            assert tag == "i", (p, tag)  # only decorative aria-hidden icon allowed
    # Affiliate box on bg-blue-50 uses text-gray-600 (not text-gray-500) for >= 4.5:1 contrast
    art_html = client.get("/blog/how-to-convert-pdf-to-word").text
    assert 'class="text-xs text-gray-600 mt-1">Affiliate link:' in art_html


def test_wcag_253_dropzone_aria_label_matches_visible_text(client):
    single_html = client.get("/pdf-to-word").text
    assert 'aria-label="Drag & Drop your file here or Select File for PDF to Word"' in single_html
    multi_html = client.get("/merge-pdf").text
    assert 'aria-label="Drag & Drop your PDF files here or Select Files to merge"' in multi_html


def test_blog_article_above_fold_image_eager_and_aspect_ratio_style(client):
    html = client.get("/blog/how-to-convert-pdf-to-word").text
    imgs = re.findall(r"<img\b[^>]*>", html)
    assert imgs
    # First article image is above the fold (loop.index0 <= 3): no loading="lazy", has explicit aspect-ratio
    assert 'loading="lazy"' not in imgs[0]
    assert 'style="aspect-ratio:' in imgs[0]


def test_font_awesome_sri_and_gtag_cookie_flags(client):
    html = client.get("/").text
    assert 'integrity="sha512-9usAa10IRO0HhonpyAIVpjrylPvoDwiPUiKdWk5t3PyolY1cOd4DSE0Ga+ri4AuTroPR5aQvXU9xC6qOPnzFeg=="' in html
    assert 'crossorigin="anonymous"' in html
    assert "gtag('config', 'G-QL5VKVW6P7', {'cookie_flags': location.protocol === 'https:' ? 'SameSite=Lax;Secure' : 'SameSite=Lax'});" in html


def test_dockerfile_non_root_and_updated_dependencies():
    import os
    import PIL
    import pypdf
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dockerfile = open(os.path.join(root, "Dockerfile"), encoding="utf-8").read()
    reqs = open(os.path.join(root, "requirements.txt"), encoding="utf-8").read()
    assert 'RUN pip install --no-cache-dir --no-deps "Pillow>=13.0.0"' in dockerfile
    assert "useradd --uid 10001" in dockerfile
    assert "/tmp/cleanfileconverter" in dockerfile and "/tmp/cleanfileconverter_lo_profile" in dockerfile
    assert "chmod -R a-w /app" in dockerfile
    assert "USER appuser" in dockerfile
    assert "pypdf>=6.21.4" in reqs
    assert tuple(int(x) for x in PIL.__version__.split(".")[:2]) >= (13, 0)
    assert tuple(int(x) for x in pypdf.__version__.split(".")[:2]) >= (6, 21)


def test_image_max_pixels_and_format_allowlist(client):
    import io
    from PIL import Image
    assert Image.MAX_IMAGE_PIXELS == 25_000_000
    # BMP is a valid Pillow format but not in ALLOWED_IMAGE_FORMATS / ALLOWED_HEIC_FORMATS
    bmp_buf = io.BytesIO()
    Image.new("RGB", (16, 16), "blue").save(bmp_buf, format="BMP")
    bmp_bytes = bmp_buf.getvalue()
    for ep, extra in (
        ("image", {"format": "jpg"}),
        ("image-to-pdf", {}),
        ("image-resizer", {"width": "10", "height": "10"}),
        ("compress-image", {"quality": "75"}),
        ("heic-to-jpg", {}),
    ):
        r = client.post(f"/api/convert/{ep}", files={"file": ("evil.png", bmp_bytes, "image/png")}, data=extra)
        assert r.status_code == 400, (ep, r.status_code)


def test_image_decompression_bomb_rejected(client, monkeypatch):
    import io
    from PIL import Image
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 1000)
    buf = io.BytesIO()
    Image.new("RGB", (50, 50), "red").save(buf, format="PNG")  # 2500 px > 1000 px cap
    r = client.post("/api/convert/image", files={"file": ("bomb.png", buf.getvalue(), "image/png")},
                    data={"format": "jpg"})
    assert r.status_code == 400


def test_pdf_magic_bytes_enforced_across_all_pdf_endpoints(client):
    fake_pdf = b"<html><body>not a pdf</body></html>"
    for ep, extra in (
        ("pdf-to-word", {}),
        ("pdf-to-jpg", {}),
        ("split-pdf", {}),
        ("rotate-pdf", {"angle": "90"}),
        ("compress-pdf", {}),
    ):
        r = client.post(f"/api/convert/{ep}", files={"file": ("fake.pdf", fake_pdf, "application/pdf")}, data=extra)
        assert r.status_code == 400, ep
    rm = client.post(
        "/api/convert/merge-pdf",
        files=[("files", ("a.pdf", fake_pdf, "application/pdf")), ("files", ("b.pdf", fake_pdf, "application/pdf"))],
    )
    assert rm.status_code == 400


def test_pdf_to_word_page_cap(client, monkeypatch):
    from conftest import make_pdf
    monkeypatch.setattr(server, "PDF_TO_WORD_MAX_PAGES", 2)
    r = client.post("/api/convert/pdf-to-word", files={"file": ("three.pdf", make_pdf(3), "application/pdf")})
    assert r.status_code == 400
    assert "2 pages" in r.json()["detail"]


def test_office_endpoints_reject_non_office_and_malicious_ooxml_zips(client):
    import io
    import zipfile
    # 1. Reject plain text / HTML disguised as .docx or .xlsx or .csv
    for ep, fname, payload in (
        ("word-to-pdf", "evil.docx", b"<!DOCTYPE html><html><iframe src='file:///etc/passwd'></iframe></html>"),
        ("word-to-pdf", "evil.doc", b"plain text not ole2"),
        ("excel-to-pdf", "evil.xlsx", b"<html><table><tr><td>1</td></tr></table></html>"),
        ("excel-to-pdf", "evil.csv", b"<!DOCTYPE html><html><body>ssrf</body></html>"),
        ("excel-to-pdf", "evil.csv", b"<?xml version='1.0'?><root/>"),
        ("excel-to-pdf", "evil.csv", b"<svg xmlns='http://www.w3.org/2000/svg'/>"),
        ("excel-to-pdf", "evil.csv", b"a,b\x00,c\n1,2,3\n"),
        ("excel-to-pdf", "evil.csv", b'col1,col2\n=WEBSERVICE("http://169.254.169.254/latest/meta-data/"),1\n'),
        ("excel-to-pdf", "evil.csv", b"a,b\n" * 3000 + b"<html><iframe src='http://169.254.169.254'/></html>"),
    ):
        r = client.post(f"/api/convert/{ep}", files={"file": (fname, payload, "application/octet-stream")})
        assert r.status_code == 400, (ep, fname)

    # 2. Reject OOXML ZIP with XXE <!ENTITY / <!DOCTYPE (both UTF-8 and UTF-16LE)
    xxe_buf = io.BytesIO()
    with zipfile.ZipFile(xxe_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><Types/>')
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("xxe.docx", xxe_buf.getvalue())}).status_code == 400

    xxe_utf16_buf = io.BytesIO()
    with zipfile.ZipFile(xxe_utf16_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "http://169.254.169.254/">]><Types/>'.encode("utf-16"))
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("xxe16.docx", xxe_utf16_buf.getvalue())}).status_code == 400

    # 3. Reject OOXML ZIP with external non-hyperlink relationship (including XML-entity obfuscated attributes)
    rel_buf = io.BytesIO()
    with zipfile.ZipFile(rel_buf, "w") as zf:
        zf.writestr("word/_rels/settings.xml.rels",
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/attachedTemplate" '
                    'Target="http://169.254.169.254/latest/meta-data/" TargetMode="External"/></Relationships>')
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("ssrf.docx", rel_buf.getvalue())}).status_code == 400

    entity_rel_buf = io.BytesIO()
    with zipfile.ZipFile(entity_rel_buf, "w") as zf:
        zf.writestr("word/_rels/document.xml.rels",
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
                    'Target="&#x66;&#x69;&#x6c;&#x65;:///etc/passwd" TargetMode="&#x45;xternal"/></Relationships>')
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("entity_lfi.docx", entity_rel_buf.getvalue())}).status_code == 400

    # 4. Reject OOXML ZIP with file:// hyperlink or INCLUDETEXT field code
    file_rel_buf = io.BytesIO()
    with zipfile.ZipFile(file_rel_buf, "w") as zf:
        zf.writestr("word/_rels/document.xml.rels",
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
                    'Target="file:///etc/passwd" TargetMode="External"/></Relationships>')
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("lfi.docx", file_rel_buf.getvalue())}).status_code == 400

    field_lfi_buf = io.BytesIO()
    with zipfile.ZipFile(field_lfi_buf, "w") as zf:
        zf.writestr("word/document.xml", '<w:document><w:body><w:p><w:r><w:instrText>INCLUDETEXT "/etc/passwd"</w:instrText></w:r></w:p></w:body></w:document>')
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("field_lfi.docx", field_lfi_buf.getvalue())}).status_code == 400

    # 5. Reject OOXML ZIP with > OFFICE_ZIP_MAX_MEMBERS
    many_buf = io.BytesIO()
    with zipfile.ZipFile(many_buf, "w") as zf:
        for i in range(server.OFFICE_ZIP_MAX_MEMBERS + 5):
            zf.writestr(f"f{i}.txt", "x")
    assert client.post("/api/convert/word-to-pdf",
                       files={"file": ("many.docx", many_buf.getvalue())}).status_code == 400


def test_csv_to_excel_neutralizes_formula_injection_and_caps_rows_cells(client, monkeypatch):
    import io
    import openpyxl
    csv_payload = b'=1+1,normal_col\n"=SUM(1,2)",hello\n"=HYPERLINK(""http://evil.tld"")",world\n'
    r = client.post("/api/convert/csv-to-excel", files={"file": ("formulas.csv", csv_payload, "text/csv")})
    assert r.status_code == 200, r.text
    xlsx_bytes = client.get(f"/api/download/{r.json()['file_id']}").content
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes))
    ws = wb.active
    for row in ws.iter_rows():
        for cell in row:
            assert cell.data_type != "f", (cell.coordinate, cell.value, cell.data_type)
    assert ws["A1"].value == "=1+1" and ws["A1"].data_type == "s"
    assert ws["A2"].value == "=SUM(1,2)" and ws["A2"].data_type == "s"

    # Row cap check
    monkeypatch.setattr(server, "MAX_CSV_ROWS", 3)
    too_many_rows = b"a,b\n1,2\n3,4\n5,6\n7,8\n"
    assert client.post("/api/convert/csv-to-excel",
                       files={"file": ("rows.csv", too_many_rows, "text/csv")}).status_code == 400

    # Cell cap check
    monkeypatch.setattr(server, "MAX_CSV_ROWS", 100)
    monkeypatch.setattr(server, "MAX_CSV_CELLS", 6)
    too_many_cells = b"a,b,c\n1,2,3\n4,5,6\n"  # (2+1)*3 = 9 > 6
    assert client.post("/api/convert/csv-to-excel",
                       files={"file": ("cells.csv", too_many_cells, "text/csv")}).status_code == 400


def test_media_duration_caps_enforced(client, monkeypatch):
    monkeypatch.setattr(server, "MAX_AUDIO_SECONDS", 1)
    monkeypatch.setattr(server, "MAX_VIDEO_SECONDS", 1)
    avi = _make_media(["-f", "lavfi", "-i", "testsrc=duration=2:size=160x120:rate=10", "-f", "lavfi", "-i",
                       "sine=duration=2", "-c:v", "mpeg4", "-c:a", "libmp3lame", "-shortest"], ".avi")
    mp3 = _make_media(["-f", "lavfi", "-i", "sine=duration=2", "-c:a", "libmp3lame"], ".mp3")
    wav = _make_media(["-f", "lavfi", "-i", "sine=duration=2"], ".wav")
    mp4 = _make_media(["-f", "lavfi", "-i", "testsrc=duration=2:size=160x120:rate=10", "-f", "lavfi", "-i",
                       "sine=duration=2", "-c:v", "libx264", "-c:a", "aac", "-shortest"], ".mp4")
    for ep, name, data in (
        ("avi-to-mp4", "clip.avi", avi),
        ("mp3-to-mp4", "song.mp3", mp3),
        ("wav-to-mp3", "sound.wav", wav),
        ("mp4-to-mp3", "video.mp4", mp4),
    ):
        r = client.post(f"/api/convert/{ep}", files={"file": (name, data)})
        assert r.status_code == 400, (ep, r.status_code)


def test_download_page_and_api_have_private_no_store_cache_header(client):
    r = client.post("/api/convert/qr-code-generator", data={"text": "https://purefileconverter.com"})
    assert r.status_code == 200
    fid = r.json()["file_id"]
    dp = client.get(f"/download-page?file_id={fid}&filename=qr-code.png")
    assert dp.status_code == 200
    assert dp.headers.get("cache-control") == "private, no-store"
    dl = client.get(f"/api/download/{fid}?filename=qr-code.png")
    assert dl.status_code == 200
    assert dl.headers.get("cache-control") == "private, no-store"


def test_onrender_host_redirects_301_to_canonical_site_url(client):
    r = client.get("/pdf-to-word?q=1", headers={"host": "cleanfileconverter.onrender.com"})
    assert r.status_code == 301
    assert r.headers["location"] == server.SITE_URL + "/pdf-to-word?q=1"
    # Single-hop redirect when both .onrender.com and trailing slash are present
    r2 = client.get("/pdf-to-word/", headers={"host": "cleanfileconverter.onrender.com"})
    assert r2.status_code == 301
    assert r2.headers["location"] == server.SITE_URL + "/pdf-to-word"
    # Single-hop redirect for pruned blog article with trailing slash or onrender.com host
    pruned_slug, target_tool = next(iter(server.REMOVED_ARTICLE_REDIRECTS.items()))
    r3 = client.get(f"/blog/{pruned_slug}/", headers={"host": "cleanfileconverter.onrender.com"})
    assert r3.status_code == 301
    assert r3.headers["location"] == server.SITE_URL + target_tool
    r4 = client.get(f"/blog/{pruned_slug}/")
    assert r4.status_code == 301
    assert r4.headers["location"] == server.SITE_URL + target_tool
    # /health remains 200 for Render internal probes
    rh = client.get("/health", headers={"host": "cleanfileconverter.onrender.com"})
    assert rh.status_code == 200


def test_client_ip_ignores_spoofed_true_client_ip_and_uses_rightmost_xff(monkeypatch):
    monkeypatch.setattr(server, "TRUST_PROXY", True)
    scope_spoof = {
        "headers": [
            (b"true-client-ip", b"1.2.3.4"),
            (b"x-forwarded-for", b"1.2.3.4, 198.51.100.7"),
        ],
        "client": ("10.0.0.1", 12345),
    }
    assert server.client_ip(scope_spoof) == "198.51.100.7"
    scope_cf = {
        "headers": [
            (b"cf-connecting-ip", b"203.0.113.9"),
            (b"true-client-ip", b"1.2.3.4"),
            (b"x-forwarded-for", b"1.2.3.4, 198.51.100.7"),
        ],
        "client": ("10.0.0.1", 12345),
    }
    assert server.client_ip(scope_cf) == "203.0.113.9"


def test_rate_limiter_bounds_key_dict_under_unique_ip_flood():
    rl = server.RateLimiter(limit=5, window=600)
    for i in range(5200):
        assert rl.check(f"198.51.{i // 256}.{i % 256}") == 0
    assert len(rl.hits) <= 5000




# ---------------- v1.4.4: no shared FAQ boilerplate, trust-page aliases, honest sitemap dates ----------------

def test_tool_faqs_are_written_per_tool_and_not_shared():
    seen = {}
    for slug, tool in server.TOOLS_CONFIG.items():
        for q, a in server.build_faqs(tool):
            assert "{" not in q + a, (slug, q)
            assert "per hour" not in a, slug  # the real limit is per 10 minutes
            assert a not in seen, (slug, seen.get(a), q)
            seen[a] = slug


def test_common_trust_page_addresses_redirect(client):
    for alias, target in server.LEGAL_ALIASES.items():
        r = client.get(f"/{alias}", headers=HTML)
        assert r.status_code == 301, alias
        assert r.headers["location"] == server.SITE_URL + target, alias


def test_sitemap_uses_real_lastmod_dates(client):
    xml = client.get("/sitemap.xml").text
    for slug, a in BLOG_ARTICLES.items():
        assert f"/blog/{slug}</loc><lastmod>{a['date_modified']}</lastmod>" in xml, slug
    assert len(set(re.findall(r"<lastmod>([^<]+)</lastmod>", xml))) > 1
