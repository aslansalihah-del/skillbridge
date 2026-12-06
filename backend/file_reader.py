"""
file_reader.py
---------------
Turns any resume file into plain text.

  PDF (text)      -> pypdf reads the text directly
  PDF (scanned)   -> each page is turned into a picture (pypdfium2) and read with OCR
  Word .docx      -> a .docx is a zip file; the text is inside word/document.xml
  Word .doc       -> old binary format; readable text is pulled out of the file
  OpenOffice .odt -> a zip file; the text is inside content.xml
  .rtf            -> formatting codes are removed, leaving the text
  .txt / .md      -> read as-is
  Images          -> PNG, JPG, JPEG, WEBP, BMP, TIFF, GIF, HEIC: read with OCR

OCR (Optical Character Recognition) = software that "reads" the letters in a picture.
We use RapidOCR, a free OCR engine that runs inside our Python server (no paid API).
"""
import html
import io
import re
import zipfile

PDF = (".pdf",)
WORD = (".docx", ".doc", ".odt", ".rtf")
TEXT = (".txt", ".md")
IMAGES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif", ".heic", ".heif")
SUPPORTED = PDF + WORD + TEXT + IMAGES


class UnsupportedFile(Exception):
    pass


def extract_text(file_bytes, filename):
    name = filename.lower()
    ext = name[name.rfind("."):] if "." in name else ""
    if ext not in SUPPORTED:
        raise UnsupportedFile(f"'{ext or filename}' files are not supported.")
    if ext in PDF:
        return _pdf(file_bytes)
    if ext == ".docx":
        return _zipped_xml(file_bytes, "word/document.xml", para="w:p", tab="w:tab", br="w:br")
    if ext == ".odt":
        return _zipped_xml(file_bytes, "content.xml", para="text:p", tab="text:tab", br="text:line-break",
                           extra_para="text:h")
    if ext == ".rtf":
        return _rtf(file_bytes.decode("latin-1", errors="ignore"))
    if ext == ".doc":
        return _old_doc(file_bytes)
    if ext in TEXT:
        return file_bytes.decode("utf-8", errors="ignore")
    return _image(file_bytes)


# ---------------------------------------------------------------- PDF
def _pdf(file_bytes):
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    if len(text.strip()) >= 40:
        return text
    # Scanned PDF (pages are pictures) -> render the first 2 pages and OCR them
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(file_bytes)
    parts = []
    for i in range(min(len(pdf), 2)):
        image = pdf[i].render(scale=1.8).to_pil()
        parts.append(_ocr_pil(image))
    return "\n".join(parts)


# ---------------------------------------------------------------- Word / OpenOffice
def _zipped_xml(file_bytes, inner, para, tab, br, extra_para=None):
    with zipfile.ZipFile(io.BytesIO(file_bytes)) as z:
        xml = z.read(inner).decode("utf-8", errors="ignore")
    xml = re.sub(rf"<{tab}\s*/>", " ", xml)
    xml = re.sub(rf"<{br}\s*/>", "\n", xml)
    xml = xml.replace(f"</{para}>", "\n")
    if extra_para:
        xml = xml.replace(f"</{extra_para}>", "\n")
    text = re.sub(r"<[^>]+>", "", xml)  # remove all remaining tags
    return html.unescape(text)


def _rtf(rtf):
    """Remove RTF formatting codes and keep the readable text."""
    skip_groups = ("fonttbl", "colortbl", "stylesheet", "info", "pict", "header", "footer",
                   "listtable", "listoverridetable", "rsidtbl", "generator", "themedata", "*")
    out, stack, skip = [], [], False
    tokens = re.finditer(r"\\([a-z]+)(-?\d+)? ?|\\'([0-9a-f]{2})|\\([^a-z])|([{}])|[\r\n]+|(.)", rtf, re.I | re.S)
    for m in tokens:
        word, arg, hexcode, symbol, brace, char = m.groups()
        if brace == "{":
            stack.append(skip)
        elif brace == "}":
            skip = stack.pop() if stack else False
        elif word:
            if word in skip_groups:
                skip = True
            elif not skip and word in ("par", "line", "row"):
                out.append("\n")
            elif not skip and word in ("tab", "cell"):
                out.append(" ")
            elif not skip and word == "u" and arg:
                out.append(chr(int(arg) % 65536))
        elif symbol == "*":
            skip = True
        elif hexcode and not skip:
            out.append(bytes.fromhex(hexcode).decode("cp1252", errors="ignore"))
        elif symbol and not skip and symbol in "\\{}":
            out.append(symbol)
        elif char and not skip:
            out.append(char)
    return "".join(out)


def _old_doc(file_bytes):
    """Old Word 97-2003 .doc. First try reading it properly; if that fails, fall back to
    pulling readable runs of text out of the file."""
    try:
        text = _doc_piece_table(file_bytes)
        if len(text.strip()) >= 20:
            return text
    except Exception:
        pass
    return _doc_fallback(file_bytes)


def _doc_piece_table(file_bytes):
    """A .doc file contains a 'piece table' that says where each piece of the main text is
    stored and whether it is 8-bit or 16-bit text. We follow it to rebuild the text."""
    import struct
    import olefile
    ole = olefile.OleFileIO(io.BytesIO(file_bytes))
    word = ole.openstream("WordDocument").read()
    flags = struct.unpack_from("<H", word, 0x0A)[0]
    table = ole.openstream("1Table" if flags & 0x0200 else "0Table").read()
    main_chars = struct.unpack_from("<i", word, 0x4C)[0]
    fc_clx, lcb_clx = struct.unpack_from("<II", word, 0x01A2)
    clx = table[fc_clx:fc_clx + lcb_clx]
    i = 0
    while clx[i] == 0x01:  # skip formatting blocks
        i += 3 + struct.unpack_from("<h", clx, i + 1)[0]
    size = struct.unpack_from("<I", clx, i + 1)[0]
    plc = clx[i + 5:i + 5 + size]
    n = (size - 4) // 12
    cps = struct.unpack_from(f"<{n + 1}i", plc, 0)
    out = []
    for k in range(n):
        start, end = cps[k], min(cps[k + 1], main_chars)
        if start >= end:
            break
        fc = struct.unpack_from("<I", plc, 4 * (n + 1) + 8 * k + 2)[0]
        if fc & 0x40000000:  # 8-bit text
            pos = (fc & 0x3FFFFFFF) // 2
            out.append(word[pos:pos + end - start].decode("cp1252", errors="ignore"))
        else:  # 16-bit text
            out.append(word[fc:fc + 2 * (end - start)].decode("utf-16-le", errors="ignore"))
    text = "".join(out)
    text = re.sub(r"[\r\x0b\x0c]", "\n", text).replace("\x07", " ")
    return re.sub(r"[\x00-\x08\x0e-\x1f]", "", text)


def _doc_fallback(file_bytes):
    # Word also stores style / font names in the file — ignore those
    junk = ("Normal", "Heading ", "Default Paragraph Font", "Table Normal", "No List", "Title", "Subtitle",
            "Office Theme", "Calibri", "Cambria", "Times New Roman", "Microsoft", "Body Text", "Root Entry",
            "WordDocument", "SummaryInformation", "DocumentSummaryInformation", "Compobj", "Symbol", "Arial")
    runs = []
    pattern = r"[A-Za-z0-9@.,:;()/+#&'%|_\-][A-Za-z0-9@.,:;()/+#&'%|_\- ]{5,}"
    for encoding in ("utf-16-le", "cp1252"):
        for offset in ((0, 1) if encoding == "utf-16-le" else (0,)):
            text = file_bytes[offset:].decode(encoding, errors="ignore")
            for run in re.findall(pattern, text):
                run = run.strip()
                if run.startswith(junk):
                    continue
                if (" " in run or "@" in run) and sum(c.isalpha() for c in run) > len(run) * 0.5:
                    runs.append(run)
    seen, lines = set(), []
    for r in runs:
        if r not in seen:
            seen.add(r)
            lines.append(r)
    return "\n".join(lines)


# ---------------------------------------------------------------- Images (OCR)
_engine = None


def _ocr_engine():
    """Load the OCR engine only the first time it's needed (it takes a few seconds)."""
    global _engine
    if _engine is None:
        from rapidocr_onnxruntime import RapidOCR
        _engine = RapidOCR()
    return _engine


def _image(file_bytes):
    from PIL import Image, ImageOps
    try:
        import pillow_heif  # lets Pillow open iPhone .heic photos
        pillow_heif.register_heif_opener()
    except ImportError:
        pass
    image = Image.open(io.BytesIO(file_bytes))
    image = ImageOps.exif_transpose(image)  # fix photos taken sideways
    return _ocr_pil(image)


def _ocr_pil(image):
    import numpy as np
    image = image.convert("RGB")
    image.thumbnail((1600, 1600))  # smaller = faster and less memory
    # use_cls=False skips the "is this text upside down?" check, which roughly halves the time
    result, _ = _ocr_engine()(np.array(image)[:, :, ::-1], use_cls=False)  # RGB -> BGR
    if not result:
        return ""
    # Each result = [box corners, text, confidence]. Put words back into lines, top to bottom.
    items = []
    for box, text, _score in result:
        ys = [p[1] for p in box]
        items.append((sum(ys) / 4, max(ys) - min(ys), min(p[0] for p in box), text))
    items.sort()
    lines, current, line_y = [], [], None
    for y, h, x, text in items:
        if line_y is not None and abs(y - line_y) > max(h, 8) * 0.6:
            lines.append(" ".join(t for _, t in sorted(current)))
            current = []
        current.append((x, text))
        line_y = y if not current[:-1] else line_y
    if current:
        lines.append(" ".join(t for _, t in sorted(current)))
    return "\n".join(lines)
