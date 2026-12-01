"""v1.6 guides for the PDF tools that had no in-depth article yet: signing, password protection and splitting.
Each one opens with a direct answer (the sentence search engines and AI assistants quote), then the details
and honest limits. Every claim about our tools matches tool_content.py and TOOLS_CONFIG."""
from blog_posts import C, H, IMG, L, O, P, SUB

ARTICLES = [
    {
        "slug": "how-to-sign-a-pdf",
        "category": "Document Guides",
        "icon": "fa-signature",
        "title": "How to Sign a PDF for Free on Any Device (No Account, No Printer)",
        "description": "Add your handwritten signature to a PDF in about thirty seconds on a phone or computer, "
                       "without printing, scanning, uploading the file or paying for an e-signature plan.",
        "tool_name": "Sign PDF",
        "tool_link": "/sign-pdf",
        "date_published": "2026-12-01",
        "date_modified": "2026-12-01",
        "content_blocks": [
            P("The quick answer: open Sign PDF, draw your signature with a finger, mouse or stylus (or type your "
              "name and pick a handwriting style), choose your PDF, click the spot on the page where the signature "
              "belongs and download the signed copy. It is free, needs no account and the document never leaves "
              "your device, because the whole thing runs inside your browser."),
            IMG("/static/how-to-sign-a-pdf.svg", "A PDF page with a handwritten signature on the signature line"),
            P("Most people who search for this are holding a lease renewal, a school trip form, a job offer or a "
              "contractor's quote, and the sender has said \"just sign and send it back\". The old routine of "
              "printing the page, signing it with a pen, scanning it and emailing the scan works, but it takes a "
              "printer, a scanner app and ten minutes. The rest of this guide walks through the faster way, explains "
              "when a simple signature is enough, and covers the situations where it isn't."),
            H("Step by step: signing a PDF in your browser"),
            O("Open the Sign PDF tool on your phone, tablet or computer. Any up-to-date browser works, including "
              "Chrome, Safari, Edge and Firefox.",
              "Create the signature. Draw it in the box, or switch to typing and choose one of the handwriting "
              "styles. If a drawing comes out shaky, clear it and try again; slower strokes look more natural.",
              "Choose the PDF you need to sign. The pages appear on screen so you can move to the right one.",
              "Use the size slider to make the signature fit the line, then click or tap where it should go. Drag "
              "it to fine-tune the position, and use undo if you placed it on the wrong page.",
              "Repeat for every place that needs a signature or initials, such as the bottom of each page of a "
              "rental agreement.",
              "Click Download signed PDF and send the new file back to whoever asked for it."),
            C("Tip: tick Remember my signature before downloading. The image is saved in your browser's own "
              "storage on that device only, so next time you can skip straight to placing it. Forget saved "
              "signature removes it again."),
            H("What actually happens to your file"),
            P("Your signature is turned into an image with a transparent background, trimmed so there is no empty "
              "border, and stamped onto the page at the exact spot you clicked. The stamping is done by pdf-lib, an "
              "open-source library that runs in the browser tab, which is why there is no upload progress bar and "
              "no file size limit. Rotated or cropped pages are handled, so the signature stays upright in every PDF "
              "viewer, including the ones built into phones."),
            P("Because nothing is sent to a server, you can sign confidential paperwork such as payslips, medical "
              "consent forms or a separation agreement without wondering where a copy ends up. You can test this "
              "yourself: load the tool, switch on airplane mode, then sign a document. It still works."),
            H("Is a signature image legally valid?"),
            P("For everyday paperwork, yes in most countries. Laws such as the US ESIGN Act and the EU's eIDAS "
              "regulation accept an electronic signature when the person clearly intended to sign and the other "
              "party agrees to receive documents electronically. A picture of your handwritten signature on a PDF "
              "that you send from your own email address meets that bar for leases, permission slips, freelance "
              "contracts, invoices, delivery notes and most HR forms. This is general information, not legal "
              "advice, so check with the organisation if the stakes are high."),
            P("There are exceptions. Some mortgage closings, notarised documents, wills and certain government "
              "filings require a certificate-based digital signature, where an identity-checking service attaches "
              "cryptographic proof of who signed. If that is required, the organisation will say so and name the "
              "service it accepts. A drawn signature is not a substitute in those cases."),
            H("Common problems and how to fix them"),
            SUB("The PDF has a signature box that does nothing when I click it"),
            P("Some forms contain a digital signature field meant for certificate signing in Adobe Acrobat. Our "
              "tool places your signature as part of the page instead, so simply click on top of the box and the "
              "signature lands there visually. The field itself is left untouched."),
            SUB("The file is locked and won't open"),
            P("If the PDF asks for a password before it opens, unlock it first with Unlock PDF using the password "
              "you were given, then sign the unlocked copy. Files that open but block editing can usually be "
              "unlocked with the password box left empty."),
            SUB("I need to fill in text as well as sign"),
            P("If the form has fillable fields, type into them in your PDF viewer first and save, then add the "
              "signature. If the fields are just printed lines, the typed-signature option can double as neat "
              "handwriting for a name or date, placed exactly like a signature."),
            SUB("The signature looks too big or too faint"),
            P("Undo it, move the size slider and place it again. Drawing with a thicker stroke on a phone, or "
              "typing the signature instead, gives a darker result that survives printing and faxing."),
            H("Good habits when signing documents online"),
            L("Read the whole document before signing, including pages you were not asked to initial.",
              "Keep a copy of the signed PDF in a folder you can find later, named with the date and the other party.",
              "Send the signed file from an email address you control, which helps show it really came from you.",
              "Do not save your signature on a shared or public computer; use Forget saved signature afterwards.",
              "If the other side needs the document smaller for an upload portal, run it through Compress PDF after signing."),
            P("Signing a PDF should take less time than finding a pen. With the browser doing the work, it does, "
              "and the document stays yours the whole way through."),
        ],
    },
    {
        "slug": "how-to-password-protect-a-pdf",
        "category": "Document Guides",
        "icon": "fa-lock",
        "title": "How to Password Protect a PDF for Free (AES-256 Encryption)",
        "description": "Lock a PDF with a password so only the right person can open it: the free method, how strong "
                       "the encryption is, how to share the password safely and what to do if you forget it.",
        "tool_name": "Protect PDF",
        "tool_link": "/protect-pdf",
        "date_published": "2026-12-01",
        "date_modified": "2026-12-01",
        "content_blocks": [
            P("The quick answer: open Protect PDF, type a password twice, choose your PDF and download the locked "
              "copy. Anyone who opens that file in any PDF reader will have to enter the password first. The file is "
              "encrypted with AES-256, the strongest option in the PDF standard, and it costs nothing and needs no "
              "account."),
            IMG("/static/how-to-password-protect-a-pdf.svg", "A PDF document with a closed padlock and a password field"),
            P("People usually reach for a password when a document is about to leave their hands: a tax return "
              "going to an accountant, a scan of a passport for a visa agent, payslips for a landlord, or medical "
              "results for a relative. Email gets forwarded, shared links get passed around and laptops get lost. "
              "A password on the PDF itself travels with the file, so it protects the content wherever the file "
              "ends up, not just while it sits in one inbox."),
            H("How to lock a PDF in three steps"),
            O("Open the Protect PDF tool and type a password of at least four characters. Type it a second time so "
              "a typo can't lock you out.",
              "Choose the PDF you want to protect. It is sent to the server over an encrypted HTTPS connection.",
              "Download the protected copy. Open it once yourself to confirm the password works before sending it."),
            P("The original file on your computer is not changed. You now have two versions: the unprotected one "
              "for your own records and the locked one to send."),
            H("How strong is the protection?"),
            P("PDF files support several kinds of encryption, and older tools still use weak ones such as 40-bit "
              "RC4, which can be broken in minutes on an ordinary laptop. Protect PDF uses 256-bit AES through the "
              "open-source pypdf library. With that setting every page, image and line of text is scrambled, and no "
              "reader can display the content without the password."),
            P("In practice, the encryption is not the weak point; the password is. A password like \"1234\" or "
              "your first name can be guessed by software that tries thousands of combinations a second. A "
              "short phrase is both easier to remember and far harder to guess."),
            L("Weak: a single word, a name, a birthday or anything under eight characters.",
              "Better: three or four unrelated words, such as \"copper-lantern-river-42\".",
              "Best: a long random password created and stored by a password manager."),
            P("Avoid reusing a password you already use for email or banking. If the PDF password ever leaks, "
              "for example because someone forwards your text message, it should not unlock anything else in "
              "your life. A separate phrase for each person you exchange documents with is a simple rule to follow."),
            H("Sharing the password safely"),
            P("The most common mistake is sending the password in the same email as the file. If that email is "
              "forwarded or the account is compromised, the lock does nothing. Send the password a different way: "
              "a text message, a phone call, a messaging app, or tell the person in advance which password you "
              "always use with them. For something you send to the same person every month, agree on a phrase once "
              "and never write it down in email at all."),
            C("If you forget the password, there is no recovery. That is the point of strong encryption: not us, "
              "not Adobe and not anyone else can open the file without it. Always keep an unprotected original "
              "somewhere safe, or save the password in a password manager."),
            H("What happens to your file on our side"),
            P("Unlike Merge, Split or Sign PDF, which run entirely in your browser, encryption needs the server. "
              "The upload travels over HTTPS, is stored under a random name, and both the original and the locked "
              "copy are deleted right after you download the result, or within one hour at the latest. The "
              "password is used once to encrypt the file and is never saved or logged. The usual upload size limit "
              "applies, so very large scans may need Compress PDF first."),
            H("Open passwords, permissions and other questions"),
            SUB("What is the difference between an open password and permissions?"),
            P("An open password (also called a user password) stops the document from being viewed at all. "
              "Permission restrictions let anyone open the file but try to block printing or copying text. Those "
              "restrictions depend on the reader software respecting them and are easy to remove, so they are not "
              "real security. Protect PDF sets an open password, which is the kind that actually keeps content "
              "private."),
            SUB("Will the recipient need special software?"),
            P("No. Adobe Reader, the viewers built into Chrome, Edge, Safari and macOS Preview, and the default apps "
              "on Android and iPhone all open AES-256 PDFs and ask for the password."),
            SUB("Can I remove the password later?"),
            P("Yes, if you know it. Unlock PDF saves a copy without the password, which is handy when you need to "
              "merge protected statements into one file or upload them to a portal that rejects locked PDFs."),
            SUB("Should I protect a PDF I am uploading to a government or bank website?"),
            P("Usually not. Many upload portals cannot read encrypted files and will reject them. Protect a file "
              "when you send it to a person; leave it unlocked when a website asks for it, since the upload itself "
              "is already encrypted."),
            P("A password on a PDF takes less than a minute to add and turns a document anyone could read into one "
              "only the intended person can open. For anything with an ID number, an account number or a medical "
              "detail on it, that minute is well spent."),
        ],
    },
    {
        "slug": "how-to-split-a-pdf",
        "category": "Document Guides",
        "icon": "fa-scissors",
        "title": "How to Split a PDF Into Separate Pages or Files (Free, No Upload)",
        "description": "Extract one page, a page range or every page of a PDF into new files, on any device and with "
                       "no size limit, because the splitting happens in your browser.",
        "tool_name": "Split PDF",
        "tool_link": "/split-pdf",
        "date_published": "2026-12-01",
        "date_modified": "2026-12-01",
        "content_blocks": [
            P("The quick answer: open Split PDF, type the pages you want (for example 1-3, 7), choose your PDF and "
              "download the new file. Leave the page box empty to save every page as its own PDF, bundled in one "
              "ZIP. Your browser does the splitting, so the document is never uploaded and there's no file size "
              "limit."),
            IMG("/static/how-to-split-a-pdf.svg", "One PDF document separating into several single-page files"),
            P("Splitting is one of the most common PDF jobs because documents rarely arrive in the shape you need. "
              "A landlord wants two pages of a forty-page bank statement. An HR portal accepts one signed page of a "
              "contract, not the whole thing. A scanner produced a single file with twenty receipts in it, and the "
              "expense system wants one receipt per upload. Each of these is a split."),
            H("How to split a PDF, step by step"),
            O("Decide which pages you need. Open the PDF in any viewer and note the page numbers shown by the "
              "viewer, not the numbers printed on the pages, which often differ because of covers and contents pages.",
              "Open Split PDF and type the pages into the box. Leave it blank if you want every page separately.",
              "Choose the PDF. The browser reads it and tells you how many pages it found.",
              "Click Split PDF. You get one new PDF containing your selection, or a ZIP of single-page files when "
              "the box was empty.",
              "Open the result to check it, then rename it to something clear before sending it on."),
            H("Writing the page selection"),
            P("The page box understands single pages, ranges and any mix of them separated by commas. A few "
              "examples cover almost every situation:"),
            L("\"5\" keeps only page five, which is perfect for pulling out a signature page.",
              "\"4-9\" keeps pages four to nine inclusive, such as one chapter of a manual.",
              "\"1, 3, 5\" keeps three separate pages and skips the ones in between.",
              "\"1-3, 7, 10-12\" builds a seven-page document from three different parts of the original.",
              "\"3, 1, 2\" keeps the pages in the order typed, so page three comes first."),
            P("That last behaviour is useful but easy to forget: pages come out in the order you type them. If you "
              "want to rearrange a whole document visually, Organize PDF shows a thumbnail of every page that you "
              "can drag into place, rotate or delete, which is easier than working out the numbers."),
            H("Why splitting in the browser matters"),
            P("Most online PDF splitters upload your document to their servers, process it there and send it back. "
              "That brings three problems: a size cap, often between 10 and 100 MB; a daily limit on free tasks; and "
              "a copy of your file sitting on someone else's computer for a while. Split PDF uses pdf-lib inside "
              "the browser tab instead. A 900-page manual or a 300 MB scan splits just as well as a two-page letter, "
              "only limited by your device's memory, and nothing goes over the internet."),
            C("Privacy check: open the tool, then turn on airplane mode before choosing your file. The split still "
              "works, which proves the document never left your device."),
            H("What is kept and what is not"),
            P("Each page keeps its text, images, links and layout exactly as they were, and the original file is "
              "never modified, so you can experiment as often as you like. Two things may not survive: bookmarks "
              "(the clickable outline in the sidebar) and fillable form fields. Both often point at pages that are "
              "no longer in the new document, so they are dropped rather than left broken. If you need a fillable "
              "form, fill it in before splitting."),
            H("Splitting for specific jobs"),
            SUB("Sending part of a bank statement"),
            P("Lenders and landlords often ask for the first page, showing your name and address, plus the page "
              "with a specific transaction. Type something like \"1, 4\" and send only those. You share what was "
              "asked for and keep the rest of your spending private."),
            SUB("Breaking up a batch scan"),
            P("Scan a stack of receipts or forms in one go, then leave the page box empty to get one PDF per page. "
              "The files in the ZIP are numbered so they stay in order, and you can rename each one as you file it."),
            SUB("Making an attachment small enough to email"),
            P("If a long report is too big to attach, split it into two halves, for example \"1-60\" and \"61-120\", "
              "and send two emails. For a single smaller file, try Compress PDF first; scanned documents often "
              "shrink a lot."),
            SUB("Removing pages you don't want"),
            P("To delete a blank page or an unwanted cover, select everything except that page, such as \"2-30\" "
              "to drop page one. For several scattered pages, Organize PDF lets you remove them by clicking."),
            SUB("Saving one chapter of an ebook or manual"),
            P("Product manuals and course packs are often hundreds of pages long, but you only need the part about "
              "your model or this week's reading. Check the contents page, add the offset for the cover pages, and "
              "type the range. A small file is quicker to open on a phone and easier to print."),
            H("Putting files back together"),
            P("Splitting and merging are two halves of the same job. Once you have the pages you need, Merge PDF "
              "combines any number of PDFs in the order you choose, also inside your browser. Together they let you "
              "assemble exactly the document someone asked for from pieces of several others, such as a signed page "
              "from one file followed by supporting documents from another."),
        ],
    },
]
