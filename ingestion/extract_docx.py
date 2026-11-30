"""Extract a .docx into clean Markdown + a formula inventory.

The hard part of this project: formulas are embedded as MathType OLE objects
(`word/embeddings/oleObject*.bin`, MTEF) plus a rendered WMF image
(`word/media/image*.wmf`) — they are NOT text. A naive text extraction drops
every formula. This module walks `word/document.xml` in document order so we:

  * keep the heading hierarchy (for parent-document retrieval later),
  * keep tables as Markdown,
  * insert a placeholder token  ⟦Fxxx⟧  at the exact position of each formula,
  * and record, for each formula, the OLE (.bin) and image (.wmf/.emf/.png)
    assets so a later stage can convert them to LaTeX.

No heavy dependencies — only lxml. MTEF parsing lives in `mtef.py`.
"""
from __future__ import annotations

import posixpath
import re
import zipfile
from dataclasses import dataclass, field

from lxml import etree

from core import outline

from .docx_grid import grid_slots
from .omml import omml_to_latex

# ---- OOXML namespaces -------------------------------------------------------
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "o": "urn:schemas-microsoft-com:office:office",
    "v": "urn:schemas-microsoft-com:vml",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def _q(tag: str) -> str:
    """'w:t' -> '{namespace}t' for ElementTree comparisons."""
    prefix, local = tag.split(":")
    return f"{{{NS[prefix]}}}{local}"


# Nhiều văn bản gõ độ bằng chữ "o" thường rồi "C"/"F" ("35 oC", "Đơn vị tính: oC"), không dùng chữ chỉ số trên.
# Chỉ đổi khi "o" không nằm giữa một từ (không đứng sau chữ cái) và C/F là một ký tự đơn.
_DEGREE_TEXT = re.compile(r"(?<![^\W\d_])o(?=[CF](?!\w))")


def _fix_degree_text(markdown: str) -> str:
    return _DEGREE_TEXT.sub("°", markdown)


def _local(tag) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


# Precompute fully-qualified tag names we test against in the hot loop.
T_T = _q("w:t")
T_TAB = _q("w:tab")
T_BR = _q("w:br")
T_CR = _q("w:cr")
T_OLE = _q("o:OLEObject")
T_IMAGEDATA = _q("v:imagedata")
T_BLIP = _q("a:blip")
T_OMATH = _q("m:oMath")
R_ID = f"{{{NS['r']}}}id"
R_EMBED = f"{{{NS['r']}}}embed"


@dataclass
class Formula:
    fid: str
    kind: str               # "ole" (MathType MTEF) or "omml" (native Word math)
    section: str            # heading path the formula sits under
    ole_target: str | None = None  # e.g. word/embeddings/oleObject1.bin
    img_target: str | None = None  # e.g. word/media/image2.wmf
    latex: str | None = None       # filled now for OMML; later for OLE
    in_table: bool = False


@dataclass
class DocResult:
    markdown: str
    formulas: list[Formula] = field(default_factory=list)
    n_headings: int = 0
    n_tables: int = 0
    n_paragraphs: int = 0
    media: list[str] = field(default_factory=list)        # all media parts
    embeddings: list[str] = field(default_factory=list)   # all embedded ole parts


def _load_rels(z: zipfile.ZipFile) -> dict[str, str]:
    """Map relationship id -> absolute part path (e.g. word/embeddings/x.bin)."""
    rels: dict[str, str] = {}
    try:
        xml = z.read("word/_rels/document.xml.rels")
    except KeyError:
        return rels
    root = etree.fromstring(xml)
    for rel in root.findall(_q("rel:Relationship")):
        rid = rel.get("Id")
        target = rel.get("Target")
        mode = rel.get("TargetMode", "Internal")
        if rid and target and mode != "External":
            # Targets are relative to the word/ folder.
            rels[rid] = posixpath.normpath(posixpath.join("word", target))
    return rels


def _load_styles(z: zipfile.ZipFile) -> dict[str, tuple[str | None, str | None]]:
    """Map ``styleId`` -> ``(w:name, w:basedOn)`` của style đoạn văn (K13).

    Chỉ lấy ``w:type="paragraph"`` (hoặc thiếu type); trả ``{}`` nếu docx không có
    ``word/styles.xml``.
    """
    try:
        xml = z.read("word/styles.xml")
    except KeyError:
        return {}
    styles: dict[str, tuple[str | None, str | None]] = {}
    for style in etree.fromstring(xml).findall(_q("w:style")):
        if style.get(_q("w:type")) not in (None, "paragraph"):
            continue
        style_id = style.get(_q("w:styleId"))
        if not style_id:
            continue
        name_el = style.find(_q("w:name"))
        based_el = style.find(_q("w:basedOn"))
        name = name_el.get(_q("w:val")) if name_el is not None else None
        based_on = based_el.get(_q("w:val")) if based_el is not None else None
        styles[style_id] = (name, based_on)
    return styles


_TOC_PREFIX_RE = re.compile(r"^toc", re.IGNORECASE)
_HEADING_ID_RE = re.compile(r"heading(\d)", re.IGNORECASE)
_HEADING_NAME_RE = re.compile(r"heading\s*(\d)", re.IGNORECASE)


def _style_heading_level(
    style_id: str,
    styles: dict[str, tuple[str | None, str | None]],
    *,
    max_hops: int = 5,
) -> int | None:
    """Cấp heading 1..9 của ``style_id`` theo ba tín hiệu, hoặc ``None`` (K13).

    Theo thứ tự: (1) ``styleId`` khớp ``heading\\d``; (2) ``w:name`` khớp
    ``heading \\d``; (3) đi theo chuỗi ``w:basedOn`` tối đa ``max_hops`` bước tới
    một style thoả (1)/(2). Style TOC (styleId hoặc tên bắt đầu ``toc``) bị loại.
    """
    current: str | None = style_id
    visited: set[str] = set()
    for _ in range(max_hops + 1):
        if not current or current in visited:
            return None
        visited.add(current)
        name, based_on = styles.get(current, (None, None))
        if _TOC_PREFIX_RE.match(current) or _TOC_PREFIX_RE.match(name or ""):
            return None
        match = _HEADING_ID_RE.match(current)
        if match:
            return int(match.group(1))
        if name:
            match = _HEADING_NAME_RE.match(name)
            if match:
                return int(match.group(1))
        current = based_on
    return None


def _heading_level(
    p,
    styles: dict[str, tuple[str | None, str | None]] | None = None,
) -> int | None:
    """Return 1..9 if the paragraph is a heading, else None.

    Trusts explicit Word heading styles. K13 bổ sung: phân giải ``styleId``
    qua ``word/styles.xml`` (``w:name="heading N"`` hoặc chuỗi ``w:basedOn`` tới
    một style heading), loại trừ style TOC. The outlineLvl attribute alone is NOT
    trusted because it is also set on list-item paragraphs in some QTKD files,
    causing body text to be misclassified as headings (QTKD_1.071 bug: 3 bullet
    lines emitted as ### headings, making sections 5.2.1 and 5.2.5 appear empty).
    See ``_numbered_outline_level`` for the one case where it is.
    """
    ppr = p.find(_q("w:pPr"))
    if ppr is None:
        return None
    pstyle = ppr.find(_q("w:pStyle"))
    style_id = (pstyle.get(_q("w:val")) or "").strip() if pstyle is not None else ""
    level = _style_heading_level(style_id, styles or {}) if style_id else None
    if level is None and not _TOC_PREFIX_RE.match(style_id):
        level = _numbered_outline_level(p, ppr)
    return level


_SECTION_NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+\S")


def _numbered_outline_level(p, ppr) -> int | None:
    """Heading gán bằng ``w:outlineLvl`` trực tiếp trên đoạn (style không phải heading).

    QTKĐ 1.159: "6.3.2 Xác định diện tích hiệu dụng" dùng style danh sách kèm
    outlineLvl 2, Word đưa nó vào mục lục như Heading 3. Chỉ tin khi chữ của đoạn mở
    đầu bằng số mục có ĐÚNG độ sâu đó (outlineLvl N <-> "a.b.c" có N + 1 thành phần),
    nên dòng gạch đầu dòng / chữ thường mang outlineLvl (bug QTKD_1.071) vẫn là body.
    """
    outline = ppr.find(_q("w:outlineLvl"))
    try:
        level = int(outline.get(_q("w:val"))) + 1 if outline is not None else None
    except (TypeError, ValueError):
        return None
    if level is None or not 1 <= level <= 9:
        return None
    m = _SECTION_NUMBER_RE.match("".join(p.itertext()).strip())
    if m is None or len(m.group(1).split(".")) != level:
        return None
    return level


_CAPTION_RE = re.compile(r"(?:Hình|Bảng)\s+\d")


def _is_body_masquerading_as_heading(text: str) -> bool:
    """Đoạn văn bị tác giả gán style Heading trong .docx nhưng thực chất là body.

    Bốn dấu hiệu (đối chiếu 0 false-positive trên toàn bộ heading thật của 7 file):
      - bullet ("- ", "– ");
      - câu dài có dấu chấm giữa chừng;
      - KẾT THÚC bằng "." / ";" — heading thật không bao giờ (bắt câu tiêu chí
        "Sai số tương đối của H3000 không được vượt quá ± 0,1 %." từng bị hoisted
        khỏi mục 5.3 thành heading riêng → fact ±0,1 % biến mất khỏi parent 5.3);
      - caption "Hình N…"/"Bảng N…" ("Hình 1. Sơ đồ kết nối AKC và H3000…").
    """
    t = text.strip()
    return (
        t.startswith("- ")
        or t.startswith("– ")
        or (len(t) > 80 and ". " in t)
        or t.endswith(".")
        or t.endswith(";")
        or bool(_CAPTION_RE.match(t))
    )


# Font ký hiệu riêng: ký tự lưu trong XML khác glyph hiển thị. "Doluong" (font đo lường
# của các QTKĐ 1.071 / 1.159 / 1.160) vẽ "Û" thành "≤": mọi chỗ dùng ("Độ ẩm tương đối:
# Û 80 %", "0,1 < P Û 6", "ĐKĐBĐ … Û 1/3 sai số cho phép") đều là "không lớn hơn". Chữ
# thường của font này hiển thị đúng như chữ, nên chỉ ánh xạ glyph đã kiểm chứng.
_FONT_GLYPHS: dict[str, dict[str, str]] = {"doluong": {"Û": "≤"}}
T_RPR = _q("w:rPr")
T_RFONTS = _q("w:rFonts")
T_VERTALIGN = _q("w:vertAlign")
T_R = _q("w:r")
W_VAL = f"{{{NS['w']}}}val"
W_ASCII = f"{{{NS['w']}}}ascii"
W_HANSI = f"{{{NS['w']}}}hAnsi"


def _font_text(t_node) -> str:
    """Chữ của một ``w:t`` theo glyph hiển thị của font run chứa nó."""
    text = t_node.text or ""
    run = t_node.getparent()
    fonts = run.find(f"{T_RPR}/{T_RFONTS}") if run is not None else None
    if fonts is None or not text:
        return text
    font = (fonts.get(W_ASCII) or fonts.get(W_HANSI) or "").casefold()
    glyphs = _FONT_GLYPHS.get(font)
    if not glyphs:
        return text
    return "".join(glyphs.get(char, char) for char in text)


def _is_degree_sign(t_node) -> bool:
    """Chữ "o" chỉ số trên ngay trước "C" hoặc "F" là ký hiệu độ (°C, °F) trong văn bản gốc."""
    run = t_node.getparent()
    if run is None or (t_node.text or "") != "o":
        return False
    vert = run.find(f"{T_RPR}/{T_VERTALIGN}")
    if vert is None or vert.get(W_VAL) != "superscript":
        return False
    following = run.getnext()
    if following is None or following.tag != T_R:
        return False
    next_text = following.find(T_T)
    return next_text is not None and (next_text.text or "")[:1] in ("C", "F")


def _inline(el, rels, formulas, section_path, *, in_table=False, counter=None):
    """Render the inline content of a paragraph/cell in document order.

    Appends discovered formulas to `formulas` and returns the text with
    ⟦Fxxx⟧ placeholders at the formula positions.
    """
    out: list[str] = []
    skip_until: list = []  # subtrees already consumed (OMML) — don't re-emit text
    for node in el.iter():
        if skip_until:
            # Drop descendants of an already-converted OMML zone.
            anc = node.getparent()
            while anc is not None:
                if anc is skip_until[0]:
                    break
                anc = anc.getparent()
            if anc is not None:
                continue
            skip_until.pop()
        tag = node.tag
        if tag == T_OMATH:
            counter[0] += 1
            fid = f"F{counter[0]:03d}"
            latex = omml_to_latex(node)
            formulas.append(Formula(fid, "omml",
                                    " > ".join(section_path) or "(root)",
                                    latex=latex, in_table=in_table))
            out.append(f" $ {latex} $ ")
            skip_until.append(node)  # don't let .iter() re-emit its m:t runs
        elif tag == T_T:
            out.append("°" if _is_degree_sign(node) else _font_text(node))
        elif tag in (T_TAB,):
            out.append(" ")
        elif tag in (T_BR, T_CR):
            out.append(" ")
        elif tag == T_OLE:
            # Chỉ OLE công thức (Equation.3, Equation.DSMT4, ...); ảnh Paintbrush, bảng tính, ... nhúng dạng
            # OLE không phải công thức, bỏ như ảnh thường. Không có ProgID thì giữ như công thức (như cũ).
            prog_id = node.get("ProgID") or ""
            if prog_id and not prog_id.startswith("Equation"):
                continue
            counter[0] += 1
            fid = f"F{counter[0]:03d}"
            ole_target = rels.get(node.get(R_ID))
            # The rendered image lives in the same <w:object> wrapper.
            img_target = None
            parent = node.getparent()
            if parent is not None:
                imagedata = parent.find(f".//{T_IMAGEDATA}")
                if imagedata is not None:
                    img_target = rels.get(imagedata.get(R_ID))
            formulas.append(Formula(fid, "ole",
                                    " > ".join(section_path) or "(root)",
                                    ole_target=ole_target, img_target=img_target,
                                    in_table=in_table))
            out.append(f" ⟦{fid}⟧ ")
    text = "".join(out)
    # collapse runaway whitespace but keep single spaces
    return re.sub(r"[ \t]{2,}", " ", text).strip()


def _assign_numbered_sections(md: list[str], formulas: list[Formula], md_index: list[int]) -> None:
    """Tài liệu không dùng style heading nhưng đánh số mục bằng đoạn thường ("2. Công thức"): gán mục cho
    công thức theo cùng cách hiểu với chunker (``core.outline``) thay vì "(root)"."""
    levels = outline.numbered_heading_levels([m.strip() for m in md])
    if not levels:
        return
    path: list[str] = []
    section_at: list[str] = []
    for i, line in enumerate(md):
        level = levels.get(i)
        if level is not None:
            path[:] = path[: level - 1]
            path.append(line.strip())
        section_at.append(" > ".join(path) or "(root)")
    for formula, i in zip(formulas, md_index):
        if 0 <= i < len(section_at) and formula.section == "(root)":
            formula.section = section_at[i]


def _cell_md(cell, rels, formulas, section_path, counter) -> str:
    """Văn bản một ô bảng: mỗi đoạn (``w:p``) render riêng, nối bằng " / ".

    Nối liền mọi đoạn làm dính chữ ở ô nhiều đoạn ("Nguyễn Đăng Vinh" + "1970"
    thành "Nguyễn Đăng Vinh1970"). Phần tử con không phải đoạn (bảng lồng...)
    vẫn render như trước, giữ đúng thứ tự tài liệu nên thứ tự công thức không đổi.
    """
    parts: list[str] = []
    for child in cell:
        if child.tag == _q("w:tcPr"):
            continue
        text = _inline(child, rels, formulas, section_path, in_table=True, counter=counter)
        if text:
            parts.append(text)
    return " / ".join(parts)


def _table_md(tbl, rels, formulas, section_path, counter) -> str:
    rows: list[list[str]] = []
    for tr in tbl.findall(_q("w:tr")):
        cells: list[str] = []
        for slot in grid_slots(tr):
            # K07: ô gộp dọc tiếp nối để trống; ô gridSpan chiếm N cột thì văn bản
            # ở cột đầu và N-1 cột sau rỗng, để lưới Markdown khớp lưới reader.
            text = (
                ""
                if slot.continues
                else _cell_md(slot.cell, rels, formulas, section_path, counter)
            )
            cells.append(text.replace("|", "\\|"))
            cells.extend([""] * (slot.span - 1))
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |",
             "| " + " | ".join(["---"] * width) + " |"]
    for r in rows[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def extract_docx(path: str) -> DocResult:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        rels = _load_rels(z)
        styles = _load_styles(z)
        doc_xml = z.read("word/document.xml")
        media = sorted(n for n in names if n.startswith("word/media/"))
        embeddings = sorted(n for n in names if n.startswith("word/embeddings/"))

    root = etree.fromstring(doc_xml)
    body = root.find(_q("w:body"))
    if body is None:
        return DocResult("", media=media, embeddings=embeddings)

    md: list[str] = []
    formulas: list[Formula] = []
    counter = [0]
    section_path: list[str] = []
    n_headings = n_tables = n_paragraphs = 0

    # công thức → vị trí đoạn trong md, để gán mục đánh số khi tài liệu không có style heading
    formula_md_index: list[int] = []
    for child in body:
        n_before = len(formulas)
        tag = child.tag
        if tag == _q("w:p"):
            n_paragraphs += 1
            level = _heading_level(child, styles)
            text = _inline(child, rels, formulas, section_path, counter=counter)
            # Guard: body text accidentally formatted with a heading style
            # (bullet / câu / caption) — see _is_body_masquerading_as_heading.
            if level is not None and _is_body_masquerading_as_heading(text):
                level = None
            if level is not None and text:
                n_headings += 1
                section_path[:] = section_path[: level - 1]
                while len(section_path) < level - 1:
                    section_path.append("")
                section_path.append(text)
                md.append(f"\n{'#' * min(level, 6)} {text}\n")
            elif text:
                md.append(text)
        elif tag == _q("w:tbl"):
            n_tables += 1
            tbl_md = _table_md(child, rels, formulas, section_path, counter)
            if tbl_md:
                md.append("\n" + tbl_md + "\n")
        formula_md_index.extend([len(md) - 1] * (len(formulas) - n_before))

    if n_headings == 0:
        _assign_numbered_sections(md, formulas, formula_md_index)

    return DocResult(
        markdown=_fix_degree_text("\n\n".join(md).strip() + "\n"),
        formulas=formulas,
        n_headings=n_headings,
        n_tables=n_tables,
        n_paragraphs=n_paragraphs,
        media=media,
        embeddings=embeddings,
    )
