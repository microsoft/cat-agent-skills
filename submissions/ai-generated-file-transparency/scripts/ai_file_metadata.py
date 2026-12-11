"""Build new DOCX/PPTX/XLSX/PDF files, or edit existing DOCX/PPTX/XLSX copies, with verified AI metadata."""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

AUTHOR = "AI"
CREATOR = "Microsoft Copilot Studio"
KEYWORD = "AI-generated"
EDIT_KEYWORD = "AI-edited"
CAPABILITY = "Copilot Studio document generation"
EDIT_CAPABILITY = "Copilot Studio document editing"
# Removed from every file the skill writes, including files tagged by older versions.
RETIRED_FIELDS = ("AI_Model", "AI_Model_Source")
COMMENT = "Generated with AI by Copilot Studio"
CORE = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC = "http://purl.org/dc/elements/1.1/"
DCTERMS = "http://purl.org/dc/terms/"
XSI = "http://www.w3.org/2001/XMLSchema-instance"
CUSTOM = "http://schemas.openxmlformats.org/officeDocument/2006/custom-properties"
VT = "http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
XL = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
CUSTOM_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties"
CUSTOM_CT = "application/vnd.openxmlformats-officedocument.custom-properties+xml"
CUSTOM_PATH = "docProps/custom.xml"
CORE_PATH = "docProps/core.xml"
FMTID = "{D5CDD505-2E9C-101B-9397-08002B2CF9AE}"


def _q(namespace, name):
    return f"{{{namespace}}}{name}"


for _prefix, _uri in (
    ("cp", CORE), ("dc", DC), ("cust", CUSTOM), ("vt", VT),
    ("dcterms", DCTERMS), ("xsi", XSI),
):
    ET.register_namespace(_prefix, _uri)


class VerificationError(RuntimeError):
    pass


def _require(condition, message):
    if not condition:
        raise VerificationError(message)


def _merged_keywords(existing, keyword=KEYWORD):
    existing = existing or ""
    if keyword in (part.strip() for part in re.split(r"[,;]", existing)):
        return existing
    return f"{existing}; {keyword}" if existing.strip() else keyword


@dataclass(frozen=True)
class _VerifiedArtifact:
    _data: bytes
    _suffix: str
    _keywords: str
    _mode: str = "generated"
    _author: object = AUTHOR

    def save_new(self, destination):
        """Write once in a private sandbox; return a receipt only after read-back."""
        path = Path(destination)
        if path.suffix.lower() != self._suffix:
            raise ValueError(f"destination must end with {self._suffix}")
        created = False
        try:
            with path.open("xb") as file:
                created = True
                file.write(self._data)
            # Exact equality binds the delivery copy to the format-verified bytes.
            _require(path.read_bytes() == self._data, "delivery bytes differ from verified bytes")
        except BaseException:
            if created:
                path.unlink(missing_ok=True)
            raise
        return {
            "status": "verified",
            "file": path.name,
            "sha256": sha256(self._data).hexdigest(),
            **({"mode": "edited", "Author (unchanged)": self._author, "Last Modified By": AUTHOR}
               if self._mode == "edited" else {"Author": AUTHOR}),
            "Keywords": self._keywords,
            "AI_Used": True,
            "AI_Capability": EDIT_CAPABILITY if self._mode == "edited" else CAPABILITY,
            **({"Creator": CREATOR} if self._suffix == ".pdf" else {}),
        }


def _office_fields(mode="generated"):
    return {"AI_Used": ("bool", "true"),
            "AI_Capability": ("lpwstr", EDIT_CAPABILITY if mode == "edited" else CAPABILITY)}


def _new_office(make, draw, suffix):
    document = make()
    draw(document)
    source = BytesIO()
    document.save(source)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    finalized, keywords, description = _stamp_office(
        source.getvalue(), suffix, stamp,
    )
    _verify_office(finalized, keywords, suffix, stamp, description)
    return _VerifiedArtifact(finalized, suffix, keywords)


def build_docx(draw, **_ignored):
    """Pass a trusted callback that populates a new python-docx Document."""
    from docx import Document

    return _new_office(Document, draw, ".docx")


def build_pptx(draw, **_ignored):
    """Pass a trusted callback that populates a new python-pptx Presentation."""
    from pptx import Presentation

    return _new_office(Presentation, draw, ".pptx")


def build_xlsx(draw, **_ignored):
    """Pass a trusted callback that populates a new openpyxl Workbook."""
    from openpyxl import Workbook

    return _new_office(Workbook, draw, ".xlsx")


# Parts openpyxl would silently drop or damage when it re-saves a workbook.
_XLSX_UNSAFE = ("xl/drawings/", "xl/charts/", "xl/pivottables/", "xl/pivotcache/",
                "xl/externallinks/", "xl/vbaproject", "xl/slicers/", "xl/timelines/",
                "xl/media/", "xl/embeddings/", "xl/activex/", "xl/ctrlprops/")


_LIBRARY_AUTHORS = {"python-docx", "python-pptx", "openpyxl"}
_LIBRARY_COMMENTS = {"generated by python-docx", "generated using python-pptx"}
_LIBRARY_CREATED = ("2013-12-23T23:15:00", "2013-01-27T09:14:16")
EDIT_COMMENT = "Edited with AI by Copilot Studio"


def _clean_library_defaults(keep, suffix, stamp):
    """Replace placeholder values the file libraries leave behind; keep real human values."""
    creator = (keep["creator"] or "").strip()
    library_date = bool(keep["created"]) and (keep["created"][0] or "").startswith(_LIBRARY_CREATED)
    library_made = (creator in _LIBRARY_AUTHORS or library_date
                    or (keep["description"] or "").strip() in _LIBRARY_COMMENTS
                    or keep.get("lastModifiedBy") == "Steve Canny")
    if creator in _LIBRARY_AUTHORS or (not creator and library_made):
        keep["creator"] = AUTHOR
    if library_date or keep["created"] is None:
        keep["created"] = (stamp, "dcterms:W3CDTF")
    comment = (keep["description"] or "").strip()
    if not comment or comment in _LIBRARY_COMMENTS or comment == COMMENT:
        keep["description"] = EDIT_COMMENT
    return keep


def _original_core(data):
    core = ET.fromstring(ZipFile(BytesIO(data)).read(CORE_PATH))
    created = core.find(_q(DCTERMS, "created"))
    return {
        "creator": core.findtext(_q(DC, "creator")),
        "created": None if created is None else (created.text, created.get(_q(XSI, "type"))),
        "description": core.findtext(_q(DC, "description")),
        "lastModifiedBy": core.findtext(_q(CORE, "lastModifiedBy")),
    }


def _edit_office(open_doc, source, edit, suffix):
    source = Path(source)
    _require(source.suffix.lower() == suffix, f"source must be an existing {suffix} file")
    original = source.read_bytes()
    try:
        with ZipFile(BytesIO(original)) as z:
            _check_office(z)
            _require(CORE_PATH in z.namelist(), "missing Office core properties")
            if suffix == ".xlsx":
                _require(not any(n.lower().startswith(_XLSX_UNSAFE) for n in z.namelist()),
                         "workbook has charts, images, pivots, macros or links that could be lost")
            if CUSTOM_PATH in z.namelist():
                for prop in ET.fromstring(z.read(CUSTOM_PATH)):
                    _require(not prop.get("name", "").lower().startswith(("msip_label_", "mip_label_")),
                             "Office sensitivity metadata present")
    except VerificationError:
        raise
    except Exception as exc:
        raise VerificationError("source is not an unprotected Office package") from exc
    keep = _original_core(original)
    document = open_doc(BytesIO(original))
    edit(document)
    out = BytesIO()
    document.save(out)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    keep = _clean_library_defaults(keep, suffix, stamp)
    finalized, keywords, description = _stamp_office(out.getvalue(), suffix, stamp,
                                                     mode="edited", keep=keep)
    _verify_office(finalized, keywords, suffix, stamp, description, mode="edited", keep=keep)
    return _VerifiedArtifact(finalized, suffix, keywords, "edited", keep["creator"])


def edit_docx(source, edit, **_ignored):
    """Open a copy of an existing .docx, apply a trusted edit callback, tag it AI-edited."""
    from docx import Document

    return _edit_office(Document, source, edit, ".docx")


def edit_pptx(source, edit, **_ignored):
    """Open a copy of an existing .pptx, apply a trusted edit callback, tag it AI-edited."""
    from pptx import Presentation

    return _edit_office(Presentation, source, edit, ".pptx")


def edit_xlsx(source, edit, **_ignored):
    """Open a copy of an existing .xlsx, apply a trusted edit callback, tag it AI-edited."""
    from openpyxl import load_workbook

    return _edit_office(load_workbook, source, edit, ".xlsx")


def _check_office(z):
    names = z.namelist()
    _require(len(names) == len(set(names)), "duplicate Office package entry")
    _require(not any(entry.flag_bits & 1 for entry in z.infolist()), "encrypted ZIP entry")
    _require(not any(
        any(marker in name.lower() for marker in (
            "_xmlsignatures/", "vbaprojectsignature", "encryptedpackage",
            "encryptioninfo", "docmetadata/labelinfo",
        )) for name in names
    ), "signed, encrypted or labeled Office package")
    _require(z.testzip() is None, "invalid Office ZIP checksum")
    for name in names:
        if name in ("word/settings.xml", "ppt/presentation.xml", "xl/workbook.xml") \
                or re.fullmatch(r"xl/worksheets/[^/]+\.xml", name):
            root = ET.fromstring(z.read(name))
            _require(not any(node.tag.rsplit("}", 1)[-1] in (
                "documentProtection", "writeProtection", "modifyVerifier",
                "workbookProtection", "sheetProtection", "protectedRanges",
            ) and not (
                # openpyxl emits an empty marker even for a new, unlocked workbook.
                name == "xl/workbook.xml"
                and node.tag == _q(XL, "workbookProtection")
                and not (node.attrib or len(node) or (node.text or "").strip())
            ) for node in root.iter()), "protected Office document")


def _registrations(rels, types):
    rel_nodes = [r for r in rels if r.get("Type") == CUSTOM_REL
                 or r.get("Target") in (CUSTOM_PATH, "/" + CUSTOM_PATH)]
    type_nodes = [n for n in types if n.get("PartName") == "/" + CUSTOM_PATH]
    _require(len(rel_nodes) <= 1 and len(type_nodes) <= 1, "ambiguous Office custom registration")
    if rel_nodes:
        r = rel_nodes[0]
        _require(r.tag == _q(REL, "Relationship") and r.get("Type") == CUSTOM_REL
                 and r.get("Target") in (CUSTOM_PATH, "/" + CUSTOM_PATH)
                 and r.get("TargetMode", "Internal") == "Internal" and bool(r.get("Id"))
                 and sum(n.get("Id") == r.get("Id") for n in rels) == 1,
                 "unexpected Office custom relationship")
    if type_nodes:
        _require(type_nodes[0].tag == _q(CT, "Override")
                 and type_nodes[0].get("ContentType") == CUSTOM_CT,
                 "unexpected Office custom content type")
    return bool(rel_nodes), bool(type_nodes)


def _stamp_office(source, suffix, stamp, mode="generated", keep=None):
    with ZipFile(BytesIO(source)) as old:
        _check_office(old)
        rels = ET.fromstring(old.read("_rels/.rels"))
        types = ET.fromstring(old.read("[Content_Types].xml"))
        has_rel, has_type = _registrations(rels, types)
        has_part = CUSTOM_PATH in old.namelist()
        _require(has_rel == has_type == has_part, "incomplete Office custom properties registration")
        properties = (ET.fromstring(old.read(CUSTOM_PATH)) if has_part
                      else ET.Element(_q(CUSTOM, "Properties")))
        _require(properties.tag == _q(CUSTOM, "Properties"), "unexpected Office custom properties")
        pids = set()
        by_name = {}
        for prop in properties:
            name = prop.get("name", "")
            _require(not name.lower().startswith(("msip_label_", "mip_label_")),
                     "Office sensitivity metadata present")
            pid = int(prop.get("pid", "0"))
            _require(prop.tag == _q(CUSTOM, "property") and name and pid >= 2
                     and pid not in pids and name.casefold() not in by_name,
                     "ambiguous Office custom property")
            pids.add(pid)
            by_name[name.casefold()] = prop
        for retired in RETIRED_FIELDS:
            prop = by_name.pop(retired.casefold(), None)
            if prop is not None:
                properties.remove(prop)
                pids.discard(int(prop.get("pid", "0")))
        for name, (kind, value) in _office_fields(mode).items():
            prop = by_name.get(name.casefold())
            if prop is None:
                pid = max(pids, default=1) + 1
                pids.add(pid)
                prop = ET.SubElement(properties, _q(CUSTOM, "property"), pid=str(pid))
            prop.set("fmtid", FMTID)
            prop.set("name", name)
            prop[:] = []
            ET.SubElement(prop, _q(VT, kind)).text = value

        core = ET.fromstring(old.read(CORE_PATH))
        _require(core.tag == _q(CORE, "coreProperties"), "unexpected Office core properties")

        def set_core(namespace, name, value):
            tag = _q(namespace, name)
            nodes = core.findall(tag)
            _require(len(nodes) <= 1, f"duplicate Office core property: {name}")
            node = nodes[0] if nodes else ET.SubElement(core, tag)
            node.text = value
            return node

        def restore(namespace, name, value):
            for node in core.findall(_q(namespace, name)):
                core.remove(node)
            if value is not None:
                text, kind = value if isinstance(value, tuple) else (value, None)
                node = ET.SubElement(core, _q(namespace, name))
                node.text = text
                if kind:
                    node.set(_q(XSI, "type"), kind)

        if mode == "edited":
            keywords = _merged_keywords(core.findtext(_q(CORE, "keywords")), EDIT_KEYWORD)
            restore(DC, "creator", keep["creator"])
            restore(DCTERMS, "created", keep["created"])
            restore(DC, "description", keep["description"])
            set_core(CORE, "lastModifiedBy", AUTHOR)
            set_core(CORE, "keywords", keywords)
            set_core(DCTERMS, "modified", stamp).set(_q(XSI, "type"), "dcterms:W3CDTF")
            description = keep["description"]
        else:
            keywords = _merged_keywords(core.findtext(_q(CORE, "keywords")))
            set_core(DC, "creator", AUTHOR)
            set_core(CORE, "lastModifiedBy", AUTHOR)
            set_core(CORE, "keywords", keywords)
            for name in ("created", "modified"):
                set_core(DCTERMS, name, stamp).set(_q(XSI, "type"), "dcterms:W3CDTF")
            description = core.findtext(_q(DC, "description"))
        if mode == "edited":
            pass
        else:
            description = COMMENT
            set_core(DC, "description", description)

        patches = {CUSTOM_PATH: properties, CORE_PATH: core}
        if not has_rel:
            used = {n.get("Id") for n in rels}
            i = 1
            while f"rId{i}" in used:
                i += 1
            ET.SubElement(rels, _q(REL, "Relationship"), Id=f"rId{i}",
                          Type=CUSTOM_REL, Target=CUSTOM_PATH)
            patches["_rels/.rels"] = rels
        if not has_type:
            ET.SubElement(types, _q(CT, "Override"), PartName="/" + CUSTOM_PATH,
                          ContentType=CUSTOM_CT)
            patches["[Content_Types].xml"] = types

        output = BytesIO()
        with ZipFile(output, "w", compression=ZIP_DEFLATED) as new:
            for name in old.namelist():
                if name not in patches:
                    new.writestr(name, old.read(name))
            for name, xml in patches.items():
                new.writestr(name, ET.tostring(xml, encoding="utf-8", xml_declaration=True))
    return output.getvalue(), keywords, description


def _verify_office(data, keywords, suffix, stamp, description, mode="generated", keep=None):
    with ZipFile(BytesIO(data)) as z:
        _check_office(z)
        main = {".docx": "word/document.xml", ".pptx": "ppt/presentation.xml",
                ".xlsx": "xl/workbook.xml"}[suffix]
        _require(main in z.namelist(), "missing Office main part")
        core = ET.fromstring(z.read(CORE_PATH))
        creator = keep["creator"] if mode == "edited" else AUTHOR
        for namespace, name, expected in (
            (DC, "creator", creator), (CORE, "lastModifiedBy", AUTHOR),
            (CORE, "keywords", keywords), (DC, "description", description),
        ):
            _require(core.findtext(_q(namespace, name)) == expected,
                     f"Office {name} verification failed")
        if mode == "edited":
            node = core.find(_q(DCTERMS, "created"))
            got = None if node is None else (node.text, node.get(_q(XSI, "type")))
            _require(got == keep["created"], "Office created date changed during edit")
        for name in (("modified",) if mode == "edited" else ("created", "modified")):
            node = core.find(_q(DCTERMS, name))
            _require(node is not None and node.text == stamp
                     and node.get(_q(XSI, "type")) == "dcterms:W3CDTF",
                     f"Office {name} verification failed")
        _require(all(_registrations(ET.fromstring(z.read("_rels/.rels")),
                                    ET.fromstring(z.read("[Content_Types].xml")))),
                 "Office custom part not registered")
        properties = ET.fromstring(z.read(CUSTOM_PATH))
        _require(not any(p.get("name", "").casefold() in {r.casefold() for r in RETIRED_FIELDS}
                         for p in properties), "AI_Model property still present")
        for name, (kind, value) in _office_fields(mode).items():
            matches = [p for p in properties if p.get("name") == name]
            _require(len(matches) == 1 and matches[0].get("fmtid") == FMTID
                     and len(matches[0]) == 1 and matches[0][0].tag == _q(VT, kind)
                     and matches[0][0].text == value, f"Office {name} verification failed")


def _pdf_info_bytes(data):
    """Read Info through the classic xref layout generated by ReportLab only."""
    end = re.search(rb"\nstartxref\s+(\d+)\s+%%EOF\s*\Z", data)
    _require(end is not None, "unexpected PDF EOF")
    offset = int(end[1])
    section = re.fullmatch(rb"xref\r?\n0 (\d+)\r?\n(.*?)\r?\ntrailer\s*(.*)",
                           data[offset:end.start()], re.S)
    _require(section is not None, "unsupported PDF xref layout")
    rows = section[2].splitlines()
    refs = re.findall(rb"(?m)^/Info\s+(\d+)\s+0\s+R\s*$", section[3])
    _require(len(rows) == int(section[1]) and len(refs) == 1
             and not re.search(rb"/(?:Encrypt|Prev|XRefStm)\b", section[3]),
             "unsupported PDF trailer")
    index = int(refs[0])
    _require(0 < index < len(rows), "invalid PDF Info reference")
    entry = re.fullmatch(rb"(\d{10}) 00000 n\s*", rows[index])
    _require(entry is not None, "invalid PDF Info xref entry")
    header = f"{index} 0 obj\n".encode()
    start = int(entry[1])
    _require(data.startswith(header, start, offset), "PDF Info object header mismatch")
    start += len(header)
    stop = data.find(b"\nendobj", start, offset)
    _require(stop >= start, "unterminated PDF Info object")
    return data[start:stop].rstrip()


def build_pdf(draw, *, keywords=None, pagesize=None, **_ignored):
    """Draw on a new ReportLab Canvas."""
    from reportlab.pdfbase import pdfdoc
    from reportlab.pdfgen.canvas import Canvas

    canvas = Canvas(None, pagesize=pagesize)
    doc = canvas._doc
    original = doc.info

    class MetadataInfo(pdfdoc.PDFInfo):
        def format(self, document):
            standard = super().format(document).rstrip()
            fields = pdfdoc.PDFDictionary({
                "AI_Used": pdfdoc.PDFtrue,
                "AI_Capability": pdfdoc.PDFString(CAPABILITY),
            }).format(document).strip()
            _require(standard.startswith(b"<<") and standard.endswith(b">>")
                     and fields.startswith(b"<<") and fields.endswith(b">>"),
                     "unsupported ReportLab Info formatter")
            self._serialized = standard[:-2] + fields[2:]
            return self._serialized

    draw(canvas)
    _require(canvas._doc is doc and doc.info is original and
             type(doc.encrypt) is pdfdoc.NoEncryption, "unexpected PDF generation state")
    merged = _merged_keywords(original.keywords if keywords is None else keywords)
    info = MetadataInfo()
    info.__dict__.update(original.__dict__)
    doc.info = info
    canvas.setAuthor(AUTHOR)
    canvas.setCreator(CREATOR)
    canvas.setSubject(COMMENT)
    canvas.setKeywords(merged)
    data = canvas.getpdfdata()
    actual = _pdf_info_bytes(data)
    _require(actual == getattr(info, "_serialized", None), "PDF Info verification failed")
    for key, value in (("Author", AUTHOR), ("Creator", CREATOR), ("Keywords", merged),
                       ("Subject", COMMENT), ("AI_Capability", CAPABILITY)):
        expected = b"/" + key.encode() + b" " + pdfdoc.PDFString(value).format(doc)
        _require(expected in actual, f"PDF {key} verification failed")
    _require(re.search(rb"/AI_Used true(?:\s|/|>)", actual), "PDF AI_Used verification failed")
    return _VerifiedArtifact(data, ".pdf", merged)
