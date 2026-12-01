"""v1.4.4 guides for tools that had no in-depth article yet: Merge PDF, Remove Background, MP4 to GIF and
the QR Code Generator. Every number here matches what the tool really does (see TOOLS_CONFIG)."""
from blog_posts import C, H, IMG, L, O, P, SUB

ARTICLES = [
    # ------------------------------------------------------------------ Merge PDF
    {
        "slug": "how-to-merge-pdf-files",
        "category": "Document Guides",
        "icon": "fa-object-group",
        "title": "How to Merge PDF Files into One — Free Methods for Windows, Mac and Online",
        "description": "Combine several PDFs into a single file for free, get the page order right the first "
                       "time, and fix a merged PDF that comes out too large to email or upload.",
        "tool_name": "Merge PDF",
        "tool_link": "/merge-pdf",
        "date_published": "2026-11-30",
        "date_modified": "2026-12-01",
        "content_blocks": [
            P("You have a signed lease, two scans of your ID and last month's bank statement, and the landlord's "
              "portal says \"upload one PDF\". Combining documents into a single file is one of the most common "
              "paperwork chores there is, and it doesn't need a paid Acrobat subscription. This guide walks through "
              "three free ways to do it, explains how to control the page order, and shows what to do when the "
              "combined file is too heavy for an email or a web form."),
            IMG("/static/merge-pdf-files-guide.svg", "Several PDF files being combined into one document"),
            H("Situations where one PDF beats several"),
            L("Job applications that accept a single attachment, so the cover letter, résumé and references have "
              "to travel together.",
              "Rental, loan and visa applications, where a reviewer wants every supporting document in one place.",
              "Expense reports that ask for all receipts from a trip as one file.",
              "Homework packets with a cover sheet, the assignment and an appendix.",
              "Scanner output, when a flatbed saved each page as its own PDF."),
            P("In each case the person on the other end is opening dozens of submissions. A single, well-ordered "
              "file is easier for them to read and less likely to have a page go missing."),
            H("Method 1: combine PDFs in your browser"),
            P("This is the quickest route on a phone, a Chromebook or a work laptop where you can't install "
              "software."),
            O("Open the free Merge PDF tool.",
              "Select or drop your PDF files. You can add more at any time, with no limit on how many.",
              "Drag the files into the right order in the list, or use the arrow buttons next to each one.",
              "Click Merge, download the combined PDF and open it once to check it."),
            P("Nothing is stamped on the pages and you don't need an account. The merge runs inside your browser, "
              "so the files are never uploaded and there's no megabyte limit; even a large stack of scans stays on "
              "your own device."),
            C("Ordering tip: rename the files with a number in front, such as 1-cover.pdf, 2-lease.pdf and "
              "3-id.pdf. File pickers sort names alphabetically, so the list already appears in the right order and "
              "you only need to drag the odd file into place."),
            H("Method 2: Preview on a Mac"),
            P("Every Mac can already combine PDFs without any upload, which makes this the best choice for very "
              "private paperwork such as passports or medical records."),
            O("Open the first PDF in Preview.",
              "Choose View > Thumbnails so the page sidebar is visible.",
              "Drag the other PDF files from Finder into the sidebar, dropping each one where it belongs.",
              "Drag thumbnails up or down to fine-tune the order.",
              "Choose File > Export as PDF and give the combined document a new name."),
            P("Exporting under a new name matters. If you simply press Save, Preview writes the extra pages into "
              "your first original, and it's easy to lose the untouched copy."),
            H("Method 3: options on Windows"),
            P("Windows has no built-in merge command. Microsoft Word can open a PDF, convert it to an editable "
              "document and then save the whole thing as PDF again, but layouts with columns or images often shift "
              "in that round trip, so it's only worth trying for plain text. Printing to \"Microsoft Print to PDF\" "
              "handles one document at a time and can't join files. For most Windows users, a browser-based tool is "
              "the least fiddly option."),
            H("Getting the page order right"),
            P("A wrong order is the mistake reviewers notice most, because it makes a careful application look "
              "rushed. A few habits prevent it:"),
            L("Number your file names before adding them, as described above.",
              "Remove pages you don't need before combining. If you only need page 3 of a 20-page statement, use "
              "Split PDF to extract that page, then add the one-page file to the merge.",
              "Straighten sideways scans with Rotate PDF first, so the reader never has to turn their head.",
              "After merging, look at the first page, the last page and every point where one document ends and "
              "the next begins."),
            H("Why the combined file is so large, and how to shrink it"),
            P("Merging doesn't compress anything. The result weighs roughly the same as all the inputs added "
              "together. That is usually fine for typed documents, which are tiny, but a single phone photo saved "
              "as a PDF can weigh several megabytes on its own."),
            SUB("Compress before or after"),
            P("Run the heaviest file through Compress PDF before merging, or compress the finished file afterwards. "
              "Image-heavy and scanned PDFs often shrink by more than half, while text stays sharp because it is "
              "still stored as text."),
            SUB("Scan smarter next time"),
            P("Use the document-scanning feature built into the Notes app on an iPhone or Google Drive on Android "
              "instead of the regular camera. These scanners crop the page, fix the perspective and save a much "
              "smaller, cleaner file than a photo. For paperwork, 150 to 200 DPI is plenty if you use a flatbed "
              "scanner."),
            H("Password-protected PDFs"),
            P("Locked files have to be unlocked before they can be combined. If the document is yours and you know "
              "the password, run it through the free Unlock PDF tool, or open it, choose Print and save a new PDF "
              "copy, then merge that copy. Don't try to get around protection on documents that belong to someone "
              "else."),
            H("Is it safe to merge personal documents online?"),
            P("The safest online tools never receive your files at all. Our Merge PDF tool works that way: the "
              "combining happens in your browser, so passports and medical records don't leave your computer. If a "
              "site does upload files, check that it uses HTTPS, deletes them automatically and doesn't force you "
              "to create an account just to download. Our article on converting files safely explains what to look "
              "for in more detail."),
            H("A final checklist before you hit send"),
            L("Every page faces the right way up.",
              "Documents appear in the order the form or reviewer asked for.",
              "There are no blank or duplicate pages.",
              "The file is under the upload or attachment limit.",
              "The file name describes the contents, such as Smith-Rental-Application.pdf, rather than "
              "merged(3).pdf."),
            P("Five minutes of checking turns a pile of separate scans into one tidy, professional document that "
              "is easy for the other person to review."),
        ],
    },
    # ------------------------------------------------------------------ Remove background
    {
        "slug": "how-to-remove-image-background",
        "category": "Image Guides",
        "icon": "fa-wand-magic-sparkles",
        "title": "How to Remove the Background from a Photo — Free, Private and No Upload",
        "description": "Cut out a person, product or logo for free, take photos that separate cleanly, and save "
                       "the result in the right format so the background stays transparent.",
        "tool_name": "Remove Background",
        "tool_link": "/remove-background",
        "date_published": "2026-11-30",
        "date_modified": "2026-11-30",
        "content_blocks": [
            P("A cut-out subject on a clean background makes a marketplace listing look professional, a headshot "
              "look polished and a slide look designed rather than thrown together. Not long ago this meant tracing "
              "edges by hand in Photoshop. Today an AI model can separate the subject from its surroundings in a "
              "few seconds. This guide explains how to do it for free, how to photograph things so they separate "
              "cleanly, and how to save the result without losing the transparency."),
            IMG("/static/remove-image-background-guide.svg",
                "A photo with its background removed, leaving the subject on a transparent layer"),
            H("Common reasons to remove a background"),
            L("Product photos for eBay, Etsy, Amazon or Facebook Marketplace, which look best on plain white.",
              "Profile pictures for LinkedIn, a résumé or a company team page.",
              "Logos and stickers that need to sit on top of any colour.",
              "Swapping a cluttered room for a neutral backdrop in a portrait.",
              "Graphics for presentations, flyers and social posts."),
            H("How to remove a background for free"),
            O("Open the Remove Background tool.",
              "Choose a JPG, PNG or WebP photo up to 25 MB.",
              "Wait while the AI finds the subject. The very first run takes longer because your browser downloads "
              "the model, about 44 MB, and then keeps it cached.",
              "Download the result as a transparent PNG."),
            C("Privacy note: this tool is different from the site's other converters. The AI model runs inside "
              "your own web browser, so the photo never leaves your device. Nothing is uploaded, which makes it a "
              "good fit for pictures of children, documents or anything personal."),
            P("Very large photos are scaled so the longest side is 2048 pixels, which is still more than enough "
              "for online stores, social media and printed flyers."),
            H("Photograph things so they cut out cleanly"),
            P("The model works by telling the subject apart from what is behind it. The more obvious that "
              "difference is, the crisper the edge. A few minutes of preparation saves a lot of touching up."),
            L("Use a plain backdrop: a wall, a sheet of poster board or an ironed bedsheet. Busy patterns confuse "
              "any background remover.",
              "Choose a contrasting colour. Put dark objects on a light background and light objects on a dark "
              "one.",
              "Light the scene evenly. Daylight from a window is ideal. Hard shadows can be mistaken for part of "
              "the object.",
              "Leave a gap between the subject and the wall so its shadow doesn't fall directly behind it.",
              "Keep the camera steady and tap to focus. A blurry outline produces a fuzzy cut-out."),
            H("Subjects that are hard for every remover"),
            SUB("Hair and fur"),
            P("Fine strands blend into whatever is behind them. Shoot against a plain wall that contrasts with the "
              "hair colour, and accept that a few wisps may soften. At normal viewing sizes nobody notices."),
            SUB("Glass, clear plastic and liquids"),
            P("Transparent objects show the background through themselves, so there is no true edge to find. A "
              "solid coloured backdrop and soft, even lighting give the model the best chance."),
            SUB("Subjects the same colour as the background"),
            P("A white mug on a white table has almost no visible boundary. Changing the backdrop colour fixes "
              "this far more reliably than any amount of editing afterwards."),
            H("PNG or JPG: the format decides whether the background stays gone"),
            P("This is where many people trip up. The JPG format has no way to store transparent pixels. If you "
              "save a cut-out as JPG, the empty area is filled with a solid colour, usually white."),
            L("Keep the PNG when you want a see-through background, for logos, stickers and anything you'll place "
              "on another colour or photo.",
              "Convert to JPG only when you actually want a solid background, for example a white product shot for "
              "a marketplace that asks for JPG uploads.",
              "Consider WebP for websites. It keeps transparency and is usually lighter than PNG."),
            P("The Image Converter switches between these formats in a couple of clicks if you need a different "
              "one later."),
            H("Making a white-background product photo"),
            O("Remove the background to get a transparent PNG.",
              "Open it in any simple editor, such as Paint, Photos, Canva or Google Slides.",
              "Place it on a white canvas, leaving a margin of space around the product.",
              "Export the finished image as JPG.",
              "If the file is heavy, run it through Compress Image so your listing loads quickly."),
            P("Marketplaces generally favour listings where the product fills most of the frame, so don't leave "
              "too much empty white space around it."),
            H("Fixing a cut-out that isn't quite right"),
            P("Sometimes the model keeps a sliver of background or trims a little too much, usually around hair, "
              "fingers or the gap between an arm and the body. Before reaching for an editor, try the cheaper fixes "
              "first. Retake the photo with more contrast between subject and backdrop, crop the original so the "
              "subject fills more of the frame, or move a little further from the wall so the shadow drops away. "
              "Each of these gives the AI a clearer boundary to follow, and a second attempt often comes out "
              "noticeably cleaner."),
            P("If a small halo of the old background remains, placing the cut-out on a similar colour hides it. A "
              "subject shot against a white wall looks perfect on a white page even if a faint edge survived."),
            H("Respect other people's photos"),
            P("Only cut out photos you took yourself or have permission to use. Product images copied from another "
              "seller and pictures of other people may be protected by copyright or privacy rules, even after the "
              "background has been changed."),
            P("With a plain backdrop, decent light and the PNG format, you can turn an ordinary phone photo into a "
              "clean, professional image in under a minute, without uploading it anywhere."),
        ],
    },
    # ------------------------------------------------------------------ MP4 to GIF
    {
        "slug": "how-to-make-a-gif-from-video",
        "category": "Media Guides",
        "icon": "fa-film",
        "title": "How to Make a GIF from a Video — Free Guide (and How to Keep It Small)",
        "description": "Turn a short MP4, MOV or WebM clip into a looping GIF, understand why GIFs get so big, "
                       "and know when a small MP4 is the better choice.",
        "tool_name": "MP4 to GIF",
        "tool_link": "/mp4-to-gif",
        "date_published": "2026-11-30",
        "date_modified": "2026-11-30",
        "content_blocks": [
            P("Animated GIFs are everywhere: reactions in group chats, click-by-click demos in support articles, "
              "a product spinning on a store page, a short loop in a slide deck. Turning one of your own clips into "
              "a GIF is easy. Keeping it from ballooning into a file that refuses to send takes a little "
              "understanding of how the format works. This guide covers both."),
            IMG("/static/make-gif-from-video-guide.svg", "A short video clip being turned into a looping GIF"),
            H("Why people still use a format from 1987"),
            P("GIF is old and, frankly, inefficient. It survives because of three things no newer format matches "
              "everywhere at once:"),
            L("It starts playing and looping on its own, with no play button and no sound to worry about.",
              "It works almost anywhere: email clients, forums, chat apps, slide software and old content systems.",
              "It is perfect for a short moment, such as a reaction, a gesture or a three-step demo."),
            H("How to make a GIF from your clip"),
            O("Trim the video down to the moment you want.",
              "Open the free MP4 to GIF converter.",
              "Upload an MP4, MOV or WebM file up to 10 MB.",
              "Download the looping GIF."),
            P("The converter uses the first 15 seconds of the clip at 12 frames per second and up to 480 pixels "
              "wide, with a colour palette built for that specific video. Those settings are chosen on purpose: "
              "they keep motion smooth while stopping the file from exploding in size."),
            C("Trim on your phone first. On an iPhone, open the video in Photos, tap Edit and drag the ends of the "
              "timeline. On Android, open it in Google Photos, tap Edit and trim. Because only the first 15 "
              "seconds are used, trimming is how you choose which section becomes the GIF."),
            H("Why a GIF is bigger than the video it came from"),
            P("This surprises almost everyone. A modern MP4 stores mostly the changes between frames, so a static "
              "background costs almost nothing. A GIF stores a long series of pictures, each limited to 256 colours, "
              "and compresses them with a method designed for simple graphics, not photographs."),
            P("Four things drive the size:"),
            L("Length. Every extra second adds another dozen frames.",
              "Width. Doubling the width roughly quadruples the number of pixels in every frame.",
              "Frame rate. Twelve frames per second looks smooth for most loops. Thirty rarely adds much.",
              "Busy footage. Camera shake, leaves, water and confetti change nearly every pixel in every frame."),
            H("How to keep a GIF small"),
            L("Aim for two to six seconds. That's long enough for a reaction or a single demo step.",
              "Hold the camera still. Propping your phone against something makes a dramatic difference.",
              "Prefer simple scenes. Screen recordings and plain backgrounds compress far better than outdoor "
              "footage.",
              "Crop to the action. A tight frame around a hand pressing a button beats a wide shot of the whole "
              "room."),
            H("GIF or MP4: which should you send?"),
            P("A short MP4 is usually five to ten times smaller than the same animation as a GIF, keeps millions of "
              "colours and can carry sound. Most social networks, messaging apps and modern websites play and even "
              "loop short videos automatically. So the real question is where the animation will be viewed."),
            L("Choose GIF for email newsletters, older forums, documentation tools and anywhere video doesn't "
              "autoplay.",
              "Choose MP4 for social media, websites you control and anything longer than a few seconds.",
              "Already have a GIF that's too heavy to upload? Converting it with GIF to MP4 often shrinks it "
              "dramatically while keeping the same frame rate."),
            H("Ideas for genuinely useful GIFs"),
            SUB("Support and how-to replies"),
            P("Record your screen while you click through a setting, convert the clip, and paste the GIF into a "
              "help article or reply. A three-second animation explains a menu path better than a paragraph of "
              "instructions."),
            SUB("Product demos"),
            P("Show a bag unzipping, a lamp switching on or a gadget folding flat. Motion catches the eye on a "
              "store page or in a newsletter where video wouldn't play."),
            SUB("Slides and presentations"),
            P("A short looping demo keeps a talk moving without anyone hunting for a play button, and it works the "
              "same whether the deck is opened in PowerPoint, Keynote or Google Slides."),
            SUB("Before-and-after comparisons"),
            P("A two-second loop that flips between the old and new version of something, such as a cleaned-up "
              "room, a redesigned web page or a restored photo, makes the change obvious at a glance. Record the "
              "two states back to back with the camera in the same spot so only the subject changes, which also "
              "keeps the file small."),
            H("Accessibility and good manners"),
            P("Animations that loop forever can be distracting, and fast flashing can be a real problem for people "
              "with photosensitive conditions. Avoid strobing light, rapid flicker and big full-screen flashes. In "
              "documents and emails, add a short text description next to the GIF, or as its alt text, so people "
              "using screen readers know what it shows. And in a long help article, a few well-chosen GIFs work "
              "better than one on every step, because a page full of moving images is tiring to read and slow to "
              "load on mobile data."),
            H("Copyright"),
            P("Making GIFs from footage you shot is always fine. Clips from films, TV shows or other people's "
              "videos are usually protected by copyright, and using them to promote a business can cause real "
              "trouble even if reaction GIFs are common in casual chat."),
            P("Keep it short, steady and simple, and your GIF will look good and still be small enough to share "
              "anywhere."),
        ],
    },
    # ------------------------------------------------------------------ QR codes
    {
        "slug": "how-to-create-a-qr-code",
        "category": "Image Guides",
        "icon": "fa-qrcode",
        "title": "How to Create a QR Code for Free — and Make Sure It Never Stops Working",
        "description": "Make a free QR code for a link, Wi-Fi network or contact details, avoid codes that "
                       "expire, and follow the printing rules that keep it scannable.",
        "tool_name": "QR Code Generator",
        "tool_link": "/qr-code-generator",
        "date_published": "2026-11-30",
        "date_modified": "2026-11-30",
        "content_blocks": [
            P("QR codes appear on restaurant tables, flyers, business cards, product boxes and wedding invitations. "
              "Generating one takes ten seconds. Generating one that still scans after it is printed, and doesn't "
              "quietly stop working months later, takes a little care. Here is how to get both right."),
            IMG("/static/create-qr-code-guide.svg", "A QR code being generated from a website link"),
            H("What you can store in a QR code"),
            L("A web address, the most common use: a menu, an online shop, a sign-up form or a review page.",
              "Wi-Fi details, so guests can join a network without typing a long password.",
              "Plain text, such as a serial number, a short message or instructions.",
              "An email address or a phone number."),
            P("The generator accepts up to 1000 characters, but shorter content produces a simpler pattern that "
              "scans faster and more reliably, especially when printed small."),
            H("How to make one"),
            O("Open the free QR Code Generator.",
              "Paste a link or type your text.",
              "Click Generate and download the PNG, about 1000 by 1000 pixels.",
              "Scan it with your own phone before using it anywhere."),
            P("There is no signup, no watermark and no limit on how many people scan it."),
            C("Wi-Fi codes use a special format: WIFI:T:WPA;S:NetworkName;P:Password;; Replace NetworkName and "
              "Password with your own details. When someone scans it, their phone offers to join the network "
              "straight away."),
            H("Static and dynamic codes: the expiry trap"),
            P("There are two kinds of QR code, and confusing them has cost small businesses a lot of money."),
            SUB("Static codes"),
            P("A static code stores your link or text directly in the black and white pattern. There is no service "
              "in the middle, so it can never be switched off. As long as the web page it points to exists, the code "
              "works. The codes made on this site are static."),
            SUB("Dynamic codes"),
            P("A dynamic code stores a short link to the generator company's own server, which then forwards "
              "visitors to your page. That lets you change the destination later and count scans, but many free "
              "trials disable the redirect unless you start paying a monthly subscription. Restaurants and shops "
              "have printed thousands of menus and boxes, only to have every code stop working when a trial "
              "ended."),
            P("If you don't need to change the destination or count scans, a static code is the safer choice. If "
              "you do want rough scan numbers, add a simple tracking tag to the end of your own link, for example "
              "?src=flyer, and read it in your website's analytics. You get the statistics without depending on "
              "anyone else's redirect server."),
            H("Printing rules that keep a code scannable"),
            L("Size: at least 2 cm, about 0.8 inches, across for anything held in the hand. For posters, a rough "
              "rule is one centimetre of code for every ten centimetres of scanning distance.",
              "Contrast: dark modules on a light background. Pale colours, and light codes on dark backgrounds, "
              "fail on many phones.",
              "Quiet zone: keep a blank margin around the code. The downloaded PNG already includes one, so don't "
              "crop it off or let text touch the edges.",
              "Sharpness: place the PNG at its full size or smaller. Stretching a small image makes the edges "
              "blurry.",
              "Test the real print: scan a sample with two different phones in ordinary lighting before ordering "
              "hundreds of copies."),
            P("The generator uses medium error correction, which means a code can still be read when a small part "
              "is scuffed or creased. It doesn't mean you can cover the middle with a large logo, so test carefully "
              "if you decorate it."),
            H("Where QR codes earn their place"),
            L("Restaurant tables and counters, linking to the menu or an ordering page.",
              "Event posters and flyers, linking to tickets or a registration form.",
              "Business cards, linking to a portfolio or contact page.",
              "Product packaging, linking to setup guides or warranty registration.",
              "Front desks and holiday rentals, sharing the Wi-Fi network.",
              "Counter signs that ask happy customers for a review."),
            H("Always add a reason to scan"),
            P("A bare code gives people no reason to pull out their phone. A few words beside it, such as \"Scan for "
              "the menu\", \"Scan to join Wi-Fi\" or \"Scan to leave a review\", noticeably increases how many people "
              "actually do it."),
            H("Keep the destination page working"),
            P("A static code points at one address forever, so the page behind it matters as much as the code "
              "itself. Before printing, make sure the link opens quickly on a phone, because nearly everyone scanning "
              "will be on mobile data. Avoid links that will change, such as a seasonal promotion page you plan to "
              "delete. A better approach is to point the code at a stable address on your own website, for example "
              "yoursite.com/menu, and simply update what that page shows. That way the printed codes never need "
              "replacing, even when the menu or offer does."),
            H("Staying safe"),
            P("Scammers sometimes stick fake codes over genuine ones on parking meters and posters, sending people "
              "to look-alike payment pages. If you run a business, check your printed codes from time to time. "
              "When you scan a code yourself, read the web address your phone shows before opening it."),
            P("Use a static code, print it large and dark enough with its margin intact, test the printed version "
              "and add a short call to action, and your QR code will keep working for as long as you need it."),
        ],
    },
]
