"""v1.6 search and AI-search readiness: crawler access, IndexNow, llms files and structured data."""
import json
import re

import server
from blog_data import BLOG_ARTICLES


def jsonld(html: str) -> list:
    return [json.loads(b.replace("<\\/", "</"))
            for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def test_robots_welcomes_search_and_ai_crawlers_but_hides_api(client):
    robots = client.get("/robots.txt").text
    for bot in server.AI_CRAWLERS:
        assert f"User-agent: {bot}\nAllow: /\nDisallow: /api/\nDisallow: /download-page\n" in robots, bot
    assert robots.startswith("User-agent: *\nAllow: /\nDisallow: /api/\n")
    assert f"Sitemap: {server.SITE_URL}/sitemap.xml" in robots


def test_indexnow_key_file_is_served_and_does_not_shadow_other_txt_files(client):
    r = client.get(f"/{server.INDEXNOW_KEY}.txt")
    assert r.status_code == 200 and r.text == server.INDEXNOW_KEY
    assert re.fullmatch(r"[0-9a-f]{32}", server.INDEXNOW_KEY)
    assert client.get("/wrongkey.txt").status_code == 404
    assert client.get("/llms.txt").text.startswith("# PureFileConverter")


def test_indexnow_script_uses_the_same_key():
    src = open("scripts/indexnow_submit.py", encoding="utf-8").read()
    assert server.INDEXNOW_KEY in src


def test_llms_txt_groups_tools_by_category_with_key_facts(client):
    body = client.get("/llms.txt").text
    assert "## Key facts" in body and f"{server.SITE_URL}/llms-full.txt" in body
    for cat in server.TOOLS_BY_CATEGORY:
        section = body.split(f"## {cat['name']}\n", 1)[1].split("\n\n", 1)[0]
        for tool in cat["tools"]:
            assert f"({server.SITE_URL}/{tool['slug']})" in section, tool["slug"]


def test_llms_full_txt_has_every_tools_steps_and_faq(client):
    r = client.get("/llms-full.txt")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    for slug, tool in server.TOOLS_CONFIG.items():
        assert f"## {tool['title']}\n\nURL: {server.SITE_URL}/{slug}\n" in r.text, slug
        assert tool["guide"]["steps"][0] in r.text, slug
        assert server.build_faqs(tool)[0][0] in r.text, slug


def test_tool_pages_have_howto_matching_visible_steps(client):
    for slug, tool in server.TOOLS_CONFIG.items():
        html = client.get(f"/{slug}").text
        howto = next(d for d in jsonld(html) if d["@type"] == "HowTo")
        assert [s["text"] for s in howto["step"]] == tool["guide"]["steps"], slug
        assert 'id="how-to"' in html, slug
        app = next(d for d in jsonld(html) if d["@type"] == "WebApplication")
        assert app["publisher"] == {"@id": server.ORG_ID}


def test_homepage_lists_every_tool_and_shares_entity_ids(client):
    blocks = {d["@type"]: d for d in jsonld(client.get("/").text)}
    assert blocks["Organization"]["@id"] == server.ORG_ID
    assert blocks["WebSite"]["@id"] == server.WEBSITE_ID
    assert blocks["ItemList"]["numberOfItems"] == len(server.TOOLS_CONFIG)


def test_articles_have_breadcrumbs_and_article_open_graph(client):
    for slug, a in BLOG_ARTICLES.items():
        html = client.get(f"/blog/{slug}").text
        crumbs = next(d for d in jsonld(html) if d["@type"] == "BreadcrumbList")
        assert crumbs["itemListElement"][-1]["item"] == f"{server.SITE_URL}/blog/{slug}"
        assert '<meta property="og:type" content="article">' in html, slug
        assert f'<meta property="article:modified_time" content="{a["date_modified"]}">' in html, slug


def test_indexable_pages_allow_large_previews_and_link_popular_tools(client):
    html = client.get("/").text
    assert "max-image-preview:large" in html
    assert 'href="/sign-pdf"' in client.get("/blog/how-to-convert-wav-to-mp3").text
    assert '<meta property="og:type" content="website">' in html


def test_verification_tags_only_when_configured(client):
    html = client.get("/").text
    assert "msvalidate.01" not in html and "google-site-verification" not in html
