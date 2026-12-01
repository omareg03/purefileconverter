"""Tool-specific FAQ answers (v1.4.4).

Until v1.4.3 every upload tool showed the same three FAQ answers ("Is it really free?", "Are my files
private?", "What is the maximum file size?"), word for word. That's a site-wide duplicated block, which
works against an AdSense "low value content" review. Each tool now gets three answers written for that
tool, followed by its own existing "faq" entry from TOOLS_CONFIG.

Placeholders filled in by server.build_faqs so the limits stay in one place:
    {mb}       maximum upload size in MB (MAX_UPLOAD_MB)
    {limit}    conversions allowed per visitor per window (RATE_LIMIT_MAX)
    {minutes}  window length in minutes (RATE_LIMIT_WINDOW)
Tools that already define their own "faqs" list in TOOLS_CONFIG (background remover, QR generator) are
not listed here.
"""

TOOL_FAQS = {
    # ------------------------------------------------------------------ Document tools
    "pdf-to-word": [
        ("Can I convert a PDF to Word for free without an account?",
         "Yes. Upload the PDF, download the .docx and you're done. There's no signup and nothing is stamped on "
         "the Word file. Each PDF can be up to {mb} MB, and every visitor can run about {limit} conversions every "
         "{minutes} minutes."),
        ("Who can see the PDF I upload?",
         "Nobody browses it. The PDF travels over HTTPS, is turned into Word on our server and is deleted as soon "
         "as you download the result, or after 1 hour at the latest. For highly sensitive paperwork, Word's own "
         "File > Open on your computer is the fully offline option."),
        ("My PDF is bigger than {mb} MB. What can I do?",
         "Run it through Compress PDF first, since big PDFs are usually big because of images, or use Split PDF "
         "to convert only the pages you actually need to edit."),
    ],
    "word-to-pdf": [
        ("Is Word to PDF free, and will the PDF carry a watermark?",
         "It's free and the PDF comes out clean, with no logo or watermark added. Documents up to {mb} MB are "
         "accepted, with a fair-use allowance of about {limit} conversions every {minutes} minutes."),
        ("Is it safe to convert a résumé or contract here?",
         "The document is sent over HTTPS, converted by LibreOffice on our server and erased right after you "
         "download the PDF, or within 1 hour if you never do. We never read, keep or share the contents."),
        ("Why should I send a PDF instead of the Word file?",
         "A PDF locks fonts, spacing and page breaks in place, so the reader sees exactly what you see on any "
         "phone or computer, and the text can't be changed by accident."),
    ],
    "csv-to-excel": [
        ("Can I turn a CSV into an Excel workbook for free?",
         "Yes. Upload the .csv and download a real .xlsx file, with no account needed. A {mb} MB CSV usually "
         "holds tens of thousands of rows, which is enough for most exports from banks, stores and CRMs."),
        ("Why do ZIP codes or dates look wrong when I open a CSV directly in Excel?",
         "A CSV is plain text, so Excel guesses each column's type and can strip leading zeros or swap day and "
         "month. Converting to .xlsx first gives you a proper workbook, but still check those columns once."),
        ("Is my spreadsheet data stored anywhere?",
         "No. Customer lists and financial exports are processed on our server and deleted after download or "
         "within 1 hour. Nobody looks at the rows."),
    ],
    "excel-to-pdf": [
        ("Is Excel to PDF free?",
         "Yes. There's no signup and no watermark. Upload an .xls, .xlsx or .csv file up to {mb} MB and download a "
         "print-ready PDF."),
        ("Can I convert a budget or invoice here safely?",
         "Workbooks are uploaded over HTTPS, printed to PDF by LibreOffice on our server and removed once you "
         "download, or after 1 hour at the most."),
        ("Will every sheet in my workbook be included?",
         "Each sheet is printed with its own page setup, one after another. Hide or delete sheets you don't want "
         "in the PDF before uploading."),
    ],
    "pdf-to-jpg": [
        ("Can I turn PDF pages into JPG images for free?",
         "Yes. Every page becomes its own 150 DPI JPG, with no account and no watermark. PDFs up to {mb} MB and 50 "
         "pages are supported."),
        ("Are the images sharp enough to print?",
         "150 DPI is made for screens, slides, social posts and email. For crisp printing, print the PDF itself, "
         "because PDF keeps text sharp at any size."),
        ("What happens to my PDF and the images afterwards?",
         "Both the PDF and the JPG or ZIP made from it are deleted from our server after download, or within "
         "1 hour."),
    ],
    "image-to-pdf": [
        ("Is Image to PDF free?",
         "Yes. Upload a JPG, PNG or WebP picture up to {mb} MB and download a single-page PDF, with no signup and "
         "no watermark."),
        ("Why would I turn a photo into a PDF?",
         "Many job, school and rental forms only accept PDF uploads. Turning a photo of a receipt, ID or signed "
         "page into a PDF gets it accepted and makes it easy to print or archive."),
        ("Are my photos kept?",
         "No. The picture and the PDF are deleted once you download, or after 1 hour. Uploaded images are never "
         "reused for anything else."),
    ],
    "merge-pdf": [
        ("Is merging PDFs free?",
         "Yes. Combine 2 to 10 PDFs into one file with no signup and no watermark. The files you pick for one "
         "merge can total up to {mb} MB."),
        ("Is it safe to merge tax forms or contracts here?",
         "All files travel over HTTPS and are erased from our server right after you download the merged PDF, or "
         "within 1 hour. For very sensitive paperwork, Preview on a Mac can merge PDFs fully offline."),
        ("My PDFs add up to more than {mb} MB. What now?",
         "Shrink the largest file with Compress PDF first, or remove pages you don't need with Split PDF, and "
         "then merge."),
    ],
    "split-pdf": [
        ("Can I split a PDF for free?",
         "Yes. Pull out the pages you need, or save every page as its own file, with no account and no watermark. "
         "PDFs up to {mb} MB are supported."),
        ("Why split a PDF instead of sending the whole thing?",
         "To share only the pages someone needs, like one page of a statement or one chapter of a report, or to "
         "get a file under an email or upload-form limit."),
        ("What happens to the pages I don't keep?",
         "Nothing is kept. The original PDF and every file made from it are deleted after download or within "
         "1 hour."),
    ],
    "compress-pdf": [
        ("Is PDF compression free?",
         "Yes, with no signup and no watermark. Upload PDFs up to {mb} MB, with about {limit} compressions every "
         "{minutes} minutes per visitor."),
        ("Will compressing make my text blurry?",
         "No. Text stays as real, searchable text, so it stays sharp. Only the images inside the PDF are "
         "shrunk, so very detailed photos may look slightly softer."),
        ("Is the compressed PDF kept on your server?",
         "No. The original and the smaller copy are deleted once you download, or after 1 hour at the latest."),
    ],
    "rotate-pdf": [
        ("Can I rotate PDF pages for free?",
         "Yes. Turn sideways or upside-down pages the right way and download the fixed PDF, free with no account, "
         "for files up to {mb} MB."),
        ("Does rotating change the quality of my PDF?",
         "No. Only the page orientation is changed. Text, images and file quality stay exactly as they were."),
        ("Are my files kept after rotating?",
         "No. They're removed from our server after you download the rotated PDF, or within 1 hour."),
    ],
    "protect-pdf": [
        ("Is Protect PDF free?",
         "Yes. Add a password to PDFs up to {mb} MB with no signup and no watermark, about {limit} files every "
         "{minutes} minutes per visitor."),
        ("How strong is the protection?",
         "The PDF is encrypted with AES-256, the strongest encryption the PDF standard offers. Adobe Reader, "
         "Chrome, Edge, Preview and phone PDF apps all ask for the password before showing any page."),
        ("Do you keep my password or my file?",
         "No. The password is used once to encrypt the file and is never stored. The original and the protected "
         "copy are deleted right after you download, or within 1 hour at the latest."),
    ],
    "unlock-pdf": [
        ("Is Unlock PDF free?",
         "Yes. Remove a password you know from PDFs up to {mb} MB, with no account and no watermark."),
        ("What kinds of locks can it remove?",
         "Two kinds: an open password (the one your PDF reader asks for, which you type in the box) and owner "
         "restrictions that block printing, copying or editing on files that already open without a password."),
        ("Is it legal to unlock a PDF?",
         "Removing the password from your own documents, like bank statements or pay stubs, is fine. Only unlock "
         "files you own or have permission to change; the tool needs the real password and can't crack one."),
    ],
    # ------------------------------------------------------------------ Image tools
    "image-converter": [
        ("Which image formats can I convert between?",
         "JPG, PNG and WebP, in any direction. It's free with no signup, for images up to {mb} MB."),
        ("Which format should I choose?",
         "JPG for photos, PNG for screenshots, logos and see-through backgrounds, and WebP for the smallest files "
         "on websites."),
        ("Do you keep my images?",
         "No. Pictures are deleted from our server after download or within 1 hour, and they're never shared."),
    ],
    "image-resizer": [
        ("Can I resize an image for free?",
         "Yes. Enter the new width and height in pixels and download the result, with no account and no "
         "watermark. JPG, PNG and WebP images up to {mb} MB work."),
        ("Will resizing make my picture blurry?",
         "Making an image smaller keeps it sharp. Making it much larger than the original can't add detail that "
         "isn't there, so big enlargements look soft."),
        ("What size should I use for email or a website?",
         "Around 1200 to 2000 pixels on the longest side is plenty for email and most websites. Social networks "
         "resize photos themselves, so you rarely need more."),
    ],
    "compress-image": [
        ("Is image compression free?",
         "Yes. Shrink JPG and WebP images up to {mb} MB, with no signup and no watermark."),
        ("Why compress images at all?",
         "Smaller pictures make web pages load faster, send faster by email and fit under the upload limits of "
         "job sites, forms and marketplaces."),
        ("Can I compress PNG files?",
         "This tool works on JPG and WebP. To shrink a PNG photo, convert it to JPG or WebP with the Image "
         "Converter first."),
    ],
    "heic-to-jpg": [
        ("Can I convert iPhone HEIC photos to JPG for free?",
         "Yes. HEIC is the format iPhones use by default, and many Windows apps and websites still can't open it. "
         "Convert to JPG here for free, with no account, for photos up to {mb} MB."),
        ("How do I stop my iPhone from saving HEIC photos?",
         "On the iPhone, open Settings > Camera > Formats and choose Most Compatible. New photos will be saved "
         "as JPG."),
        ("Are my photos private?",
         "Photos are uploaded over HTTPS, converted and deleted right after download, or within 1 hour. We never "
         "look at or keep your pictures."),
    ],
    # ------------------------------------------------------------------ Media tools
    "mp4-to-mp3": [
        ("Can I extract the audio from an MP4 for free?",
         "Yes. Upload an MP4 up to {mb} MB and download just the sound as an MP3, with no signup."),
        ("What is this useful for?",
         "Keeping a lecture, interview, sermon or song from a video so you can listen without the picture, in a "
         "much smaller file."),
        ("Can I extract audio from any video?",
         "Only from videos you made or have permission to use. Copying music or soundtracks you don't own can "
         "break copyright law."),
    ],
    "wav-to-mp3": [
        ("Is WAV to MP3 free?",
         "Yes, with no account and no watermark. WAV recordings up to {mb} MB are supported."),
        ("Why convert WAV to MP3?",
         "WAV is uncompressed, so it's huge. An MP3 is usually around a tenth of the size and sounds nearly the "
         "same on phones and headphones, so it's easier to share and store."),
        ("Should I delete the WAV afterwards?",
         "If you might edit the recording later, keep the original WAV and share the MP3. MP3 throws away a "
         "little detail that can't be recovered."),
    ],
    "avi-to-mp4": [
        ("Can I convert AVI to MP4 for free?",
         "Yes, with no signup. AVI videos up to {mb} MB are converted to MP4 with H.264 video and AAC audio."),
        ("Why convert AVI to MP4?",
         "AVI is an older format that many phones, smart TVs and websites no longer play. MP4 plays almost "
         "everywhere and is usually smaller."),
        ("Are my videos kept?",
         "No. They're deleted from our server after you download the MP4, or within 1 hour."),
    ],
    "mp3-to-mp4": [
        ("Why would I turn an MP3 into an MP4?",
         "Some platforms, such as YouTube, only accept video uploads. Wrapping your audio in an MP4 lets you post "
         "a song, podcast episode or voice recording there."),
        ("Is MP3 to MP4 free?",
         "Yes, with no signup and no watermark. Audio files up to {mb} MB are supported."),
        ("What happens to my audio file?",
         "The MP3 and the video made from it are deleted after you download, or within 1 hour."),
    ],
    "mp4-to-gif": [
        ("Can I turn a video clip into a GIF for free?",
         "Yes. Upload an MP4, MOV or WebM clip up to {mb} MB and download a looping GIF, with no account and no "
         "watermark."),
        ("Why is my GIF bigger than the video?",
         "GIF is a 1980s format that stores frames as separate pictures with only 256 colours, so it's far less "
         "efficient than MP4. Short, steady clips make the smallest GIFs."),
        ("Where can I use the GIF?",
         "Chat apps, email, slides, forums and how-to guides. A GIF plays and loops automatically, with no play "
         "button."),
    ],
    "gif-to-mp4": [
        ("Is GIF to MP4 free?",
         "Yes, with no signup. Animated GIFs up to {mb} MB are supported."),
        ("Will the MP4 loop like the GIF did?",
         "The video file itself plays once. Most chat apps and social networks loop short videos automatically, "
         "and in PowerPoint or Keynote you can set it to loop."),
        ("Is my GIF kept after converting?",
         "No. The GIF and the MP4 are deleted from our server after download, or within 1 hour."),
    ],
}
