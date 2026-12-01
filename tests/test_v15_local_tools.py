"""v1.5: in-browser ("no upload") tools, Organize/Sign PDF pages, and Protect/Unlock PDF endpoints."""
import io

import pytest
from pypdf import PdfReader, PdfWriter

import server
from conftest import make_pdf

LOCAL_TOOLS = {
    "merge-pdf": "merge", "split-pdf": "split", "rotate-pdf": "rotate", "organize-pdf": "organize",
    "sign-pdf": "sign", "image-to-pdf": "images-to-pdf", "compress-image": "compress-image",
}


def download(client, result):
    r = client.get(f"/api/download/{result['file_id']}")
    assert r.status_code == 200
    return r.content


@pytest.mark.parametrize("slug,mode", LOCAL_TOOLS.items())
def test_local_tool_pages_run_in_the_browser(client, slug, mode):
    tool = server.TOOLS_CONFIG[slug]
    assert tool["client_side"] == "local" and tool["local_mode"] == mode
    html = client.get(f"/{slug}").text
    assert f'data-mode="{mode}"' in html
    assert "/static/local-tools.js" in html and "/static/local-tools.css" in html
    assert "never leave your device" in html
    assert "{{ tool.endpoint }}" not in html and "fetch('" not in html  # nothing is posted to the server
    for claim in ("converted on our server", "maximum upload size", "deleted after 1 hour", "deleted after download"):
        assert claim not in html, (slug, claim)


def test_local_tool_scripts_load_only_what_they_need(client):
    assert "fflate" in client.get("/split-pdf").text and "fflate" not in client.get("/merge-pdf").text
    assert "pdf-lib" not in client.get("/compress-image").text
    assert "pdf-lib" in client.get("/sign-pdf").text


@pytest.mark.parametrize("path", [
    "/static/local-tools.js", "/static/local-tools.css", "/static/vendor/pdf-lib-1.17.1.min.js",
    "/static/vendor/fflate-0.8.3.min.js", "/static/vendor/pdfjs-4.10.38.min.js",
    "/static/vendor/pdfjs-4.10.38.worker.min.js",
])
def test_self_hosted_libraries_are_served(client, path):
    r = client.get(path)
    assert r.status_code == 200 and len(r.content) > 1000
    ctype = r.headers["content-type"]
    assert ("javascript" in ctype) if path.endswith(".js") else ("css" in ctype), ctype


def test_image_to_pdf_accepts_several_images_and_has_page_size(client):
    html = client.get("/image-to-pdf").text
    assert 'multiple' in html and 'id="pageSizeSelect"' in html
    assert 'aria-label="Drag & Drop your images here or Select Files for Image to PDF"' in html


# ---------------- Protect PDF ----------------

def test_protect_pdf_encrypts_with_aes256(client):
    r = client.post("/api/convert/protect-pdf", files={"file": ("bank.pdf", make_pdf(2), "application/pdf")},
                    data={"password": "s3cret-pass"})
    assert r.status_code == 200, r.text
    assert r.json()["filename"] == "bank_protected.pdf"
    reader = PdfReader(io.BytesIO(download(client, r.json())))
    assert reader.is_encrypted
    assert not reader.decrypt("wrong")
    assert reader.decrypt("s3cret-pass")
    assert len(reader.pages) == 2
    assert reader.trailer["/Encrypt"]["/V"] == 5  # AES-256


@pytest.mark.parametrize("pw", ["", "abc", "x" * 129])
def test_protect_pdf_rejects_bad_passwords(client, pw):
    r = client.post("/api/convert/protect-pdf", files={"file": ("a.pdf", make_pdf(1), "application/pdf")},
                    data={"password": pw})
    assert r.status_code in (400, 422)


def test_protect_pdf_rejects_non_pdf(client):
    r = client.post("/api/convert/protect-pdf", files={"file": ("a.pdf", b"<html>no</html>", "application/pdf")},
                    data={"password": "goodpass"})
    assert r.status_code == 400


def _encrypted(user="", owner="owner-pw", pages=1):
    w = PdfWriter(clone_from=PdfReader(io.BytesIO(make_pdf(pages))))
    w.encrypt(user_password=user, owner_password=owner, algorithm="AES-128")
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


# ---------------- Unlock PDF ----------------

def test_unlock_pdf_with_correct_password(client):
    r = client.post("/api/convert/unlock-pdf", files={"file": ("stmt.pdf", _encrypted("1990", pages=3), "application/pdf")},
                    data={"password": "1990"})
    assert r.status_code == 200, r.text
    out = PdfReader(io.BytesIO(download(client, r.json())))
    assert not out.is_encrypted and len(out.pages) == 3
    assert r.json()["filename"] == "stmt_unlocked.pdf"


def test_unlock_pdf_removes_owner_restrictions_without_password(client):
    r = client.post("/api/convert/unlock-pdf", files={"file": ("r.pdf", _encrypted(""), "application/pdf")})
    assert r.status_code == 200, r.text
    assert not PdfReader(io.BytesIO(download(client, r.json()))).is_encrypted


def test_unlock_pdf_wrong_password_is_explained(client):
    r = client.post("/api/convert/unlock-pdf", files={"file": ("s.pdf", _encrypted("right"), "application/pdf")},
                    data={"password": "wrong"})
    assert r.status_code == 400 and "didn't work" in r.json()["detail"]
    r = client.post("/api/convert/unlock-pdf", files={"file": ("s.pdf", _encrypted("right"), "application/pdf")})
    assert r.status_code == 400 and "needs a password" in r.json()["detail"]


def test_unlock_pdf_on_unprotected_file(client):
    r = client.post("/api/convert/unlock-pdf", files={"file": ("p.pdf", make_pdf(1), "application/pdf")})
    assert r.status_code == 400 and "nothing to unlock" in r.json()["detail"]


def test_protect_then_unlock_round_trip(client):
    r = client.post("/api/convert/protect-pdf", files={"file": ("d.pdf", make_pdf(2), "application/pdf")},
                    data={"password": "round-trip"})
    locked = download(client, r.json())
    r = client.post("/api/convert/unlock-pdf", files={"file": ("d_protected.pdf", locked, "application/pdf")},
                    data={"password": "round-trip"})
    assert r.status_code == 200
    assert len(PdfReader(io.BytesIO(download(client, r.json()))).pages) == 2


def test_password_pages_have_labelled_inputs(client):
    html = client.get("/protect-pdf").text
    assert 'id="pdfPassword"' in html and 'id="pdfPassword2"' in html and 'for="pdfPassword2"' in html
    html = client.get("/unlock-pdf").text
    assert 'id="pdfPassword"' in html and 'id="pdfPassword2"' not in html
    assert "formData.append('password', password)" in html


# ---------------- Security regression tests (v1.5 pre-merge review) ----------------

MALFORMED = {
    "deep-nesting": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R /X " + b"[" * 50000 + b"]" * 50000
                    + b" >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF",
    "page-tree-loop": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages "
                      b"/Kids [2 0 R] /Count 1 >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF",
    "huge-count": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages "
                  b"/Kids [] /Count 999999999 >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF",
    "garbage": b"%PDF-1.7\n" + bytes(range(256)) * 200,
}


@pytest.mark.parametrize("name", MALFORMED)
@pytest.mark.parametrize("ep,data", [("protect-pdf", {"password": "goodpass"}), ("unlock-pdf", {})])
def test_password_endpoints_reject_malformed_pdfs_cleanly(client, name, ep, data):
    r = client.post(f"/api/convert/{ep}", files={"file": ("x.pdf", MALFORMED[name], "application/pdf")}, data=data)
    assert r.status_code == 400, (name, ep, r.status_code)


def test_password_endpoints_enforce_page_cap(client):
    big = make_pdf(server.PDF_TOOLS_MAX_PAGES + 1)
    r = client.post("/api/convert/protect-pdf", files={"file": ("big.pdf", big, "application/pdf")},
                    data={"password": "goodpass"})
    assert r.status_code == 400 and "too many pages" in r.json()["detail"]
    r = client.post("/api/convert/unlock-pdf", files={"file": ("big.pdf", _encrypted("pw", pages=server.PDF_TOOLS_MAX_PAGES + 1),
                                                                "application/pdf")}, data={"password": "pw"})
    assert r.status_code == 400 and "too many pages" in r.json()["detail"]


def test_password_endpoints_sanitize_download_names(client):
    for evil in ("<img src=x onerror=alert(1)>.pdf", "../../../../etc/passwd.pdf"):
        r = client.post("/api/convert/unlock-pdf", files={"file": (evil, _encrypted("pw"), "application/pdf")},
                        data={"password": "pw"})
        name = r.json()["filename"]
        assert "<" not in name and "/" not in name and ".." not in name, name


def test_unicode_password_round_trip(client):
    pw = "пароль🔒密码"
    r = client.post("/api/convert/protect-pdf", files={"file": ("u.pdf", make_pdf(1), "application/pdf")},
                    data={"password": pw})
    assert PdfReader(io.BytesIO(download(client, r.json()))).decrypt(pw)


def test_saved_signature_is_validated_before_use(client):
    js = client.get("/static/local-tools.js").text
    assert "SIG_RE.test(v)" in js and "data:image\\/png;base64" in js
    assert "innerHTML" not in js and "eval(" not in js
