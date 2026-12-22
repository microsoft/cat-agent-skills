from datetime import datetime, timezone
import hashlib
import io
import os
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch
from uuid import uuid4
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from docx import Document
from docx.oxml import OxmlElement
from openpyxl import load_workbook
from openpyxl.packaging.custom import StringProperty
from pypdf import PdfReader
from pypdf.generic import BooleanObject
from pptx import Presentation

from ai_file_metadata import (VerificationError, build_docx, build_pdf, build_pptx, build_xlsx,
                              edit_docx, edit_pptx, edit_xlsx)


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.run_dir = Path(os.environ["AI_METADATA_TEST_DIR"]) / f"case-{uuid4().hex}"
        self.run_dir.mkdir()
        self.addCleanup(shutil.rmtree, self.run_dir)

    def check_office(self, path, start, *, extras=None):
        with ZipFile(path) as package:
            self.assertIsNone(package.testzip())
            core = ET.fromstring(package.read("docProps/core.xml"))
            self.assertEqual(core.findtext("{http://purl.org/dc/elements/1.1/}creator"), "AI")
            self.assertEqual(core.findtext(
                "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}lastModifiedBy"
            ), "AI")
            self.assertEqual(core.findtext(
                "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}keywords"
            ), "budget; planning; AI-generated")
            for name in ("created", "modified"):
                value = core.findtext("{http://purl.org/dc/terms/}" + name)
                self.assertTrue(value.endswith("Z"))
                stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
                self.assertLessEqual(start, stamp)
                self.assertLessEqual(stamp, datetime.now(timezone.utc))
            props = ET.fromstring(package.read("docProps/custom.xml"))
            vt = "{http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes}"
            self.assertEqual({node.get("name"): (node[0].tag, node[0].text) for node in props}, {
                "AI_Used": (vt + "bool", "true"),
                "AI_Capability": (vt + "lpwstr", "Copilot Studio document generation"),
                **(extras or {}),
            })
            rels = ET.fromstring(package.read("_rels/.rels"))
            self.assertEqual([r.get("Target") for r in rels
                              if r.get("Type").endswith("/custom-properties")], ["docProps/custom.xml"])
            types = ET.fromstring(package.read("[Content_Types].xml"))
            self.assertEqual([t.get("ContentType") for t in types
                              if t.get("PartName") == "/docProps/custom.xml"],
                             ["application/vnd.openxmlformats-officedocument.custom-properties+xml"])

    def test_docx_body_and_existing_keywords(self):
        def draw(doc):
            doc.add_paragraph("Document body")
            doc.core_properties.keywords = "budget; planning"
            doc.core_properties.comments = "Replace this core description"

        output = self.run_dir / "test.docx"
        start = datetime.now(timezone.utc).replace(microsecond=0)
        receipt = build_docx(draw).save_new(output)
        reopened = Document(output)
        self.assertEqual(reopened.paragraphs[0].text, "Document body")
        self.assertEqual(reopened.core_properties.comments, "Generated with AI by Copilot Studio")
        with ZipFile(output) as package:
            self.assertNotIn("word/comments.xml", package.namelist())
        self.check_office(output, start)
        self.assertEqual(receipt["sha256"], hashlib.sha256(output.read_bytes()).hexdigest())

    def test_pptx_slides_and_no_duplicate_marker(self):
        def draw(ppt):
            for title in ("Slide A", "Slide B"):
                ppt.slides.add_slide(ppt.slide_layouts[0]).shapes.title.text = title
            ppt.core_properties.keywords = "budget; planning; AI-generated"

        output = self.run_dir / "test.pptx"
        start = datetime.now(timezone.utc).replace(microsecond=0)
        build_pptx(draw).save_new(output)
        reopened = Presentation(output)
        self.assertEqual([s.shapes.title.text for s in reopened.slides], ["Slide A", "Slide B"])
        self.assertEqual(reopened.core_properties.comments, "Generated with AI by Copilot Studio")
        self.check_office(output, start)

    def test_xlsx_cells_formula_and_registered_metadata(self):
        def draw(book):
            book.active.append(["Budget", 42])
            book.active["B2"] = "=B1*2"
            book.properties.keywords = "budget; planning"
            book.custom_doc_props.append(StringProperty(name="Other", value="kept"))

        output = self.run_dir / "test.xlsx"
        start = datetime.now(timezone.utc).replace(microsecond=0)
        receipt = build_xlsx(draw).save_new(output)
        reopened = load_workbook(output)
        self.assertEqual(tuple(reopened.active.values), (("Budget", 42), (None, "=B1*2")))
        self.assertEqual(reopened.properties.creator, "AI")
        self.assertEqual(reopened.properties.lastModifiedBy, "AI")
        self.assertIs(reopened.custom_doc_props["AI_Used"].value, True)
        self.assertNotIn("AI_Model", receipt)
        vt = "{http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes}"
        self.check_office(output, start,
                          extras={"Other": (vt + "lpwstr", "kept")})

    def test_pdf_content_standard_and_typed_custom_info(self):
        def draw(canvas):
            canvas.setKeywords("budget; planning")
            canvas.drawString(72, 720, "Agenda")
            canvas.showPage()
            canvas.drawString(72, 720, "Next steps")

        output = self.run_dir / "test.pdf"
        receipt = build_pdf(draw).save_new(output)
        reader = PdfReader(io.BytesIO(output.read_bytes()), strict=True)
        self.assertEqual([p.extract_text().strip() for p in reader.pages], ["Agenda", "Next steps"])
        for key, value in {
            "/Author": "AI",
            "/Creator": "Microsoft Copilot Studio",
            "/Keywords": "budget; planning; AI-generated",
            "/AI_Capability": "Copilot Studio document generation",
        }.items():
            self.assertEqual(reader.metadata[key], value)
        flag = reader.metadata["/AI_Used"]
        self.assertIsInstance(flag, BooleanObject)
        self.assertIs(flag.value, True)
        self.assertNotIn("/AI_Model", reader.metadata)
        self.assertNotIn("/AI_Model_Source", reader.metadata)
        self.assertEqual(receipt, {
            "status": "verified",
            "file": output.name,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "Author": "AI",
            "Creator": "Microsoft Copilot Studio",
            "Keywords": "budget; planning; AI-generated",
            "AI_Used": True,
            "AI_Capability": "Copilot Studio document generation",
        })

    def test_no_file_type_writes_model_fields(self):
        legacy = {"verified_model": "Actual Alt Model", "configured_model": "Fixture Model"}
        pdf = self.run_dir / "model.pdf"
        receipt = build_pdf(lambda c: c.drawString(72, 720, "x"), **legacy).save_new(pdf)
        info = PdfReader(pdf, strict=True).metadata
        self.assertEqual({k for k in info if k.startswith("/AI_")}, {"/AI_Used", "/AI_Capability"})
        self.assertNotIn("AI_Model", receipt)
        for index, (builder, draw) in enumerate((
            (build_docx, lambda d: d.add_paragraph("x")),
            (build_pptx, lambda p: p.slides.add_slide(p.slide_layouts[6])),
            (build_xlsx, lambda b: b.active.append(["x"])),
        )):
            path = self.run_dir / f"model-{index}{('.docx', '.pptx', '.xlsx')[index]}"
            receipt = builder(draw, **legacy).save_new(path)
            with ZipFile(path) as package:
                names = {n.get("name") for n in ET.fromstring(package.read("docProps/custom.xml"))}
            self.assertEqual(names, {"AI_Used", "AI_Capability"})
            self.assertNotIn("AI_Model", receipt)
            self.assertNotIn("AI_Model_Source", receipt)

    def test_existing_user_file_is_unchanged_on_destination_collision(self):
        path = self.run_dir / "existing.docx"
        existing = Document()
        existing.core_properties.author = "Existing author"
        existing.save(path)
        original = path.read_bytes()
        with self.assertRaises(FileExistsError):
            build_docx(lambda d: d.add_paragraph("New content")).save_new(path)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(Document(path).core_properties.author, "Existing author")

    def test_protected_creation_is_refused(self):
        def protect(doc):
            doc.settings.element.append(OxmlElement("w:documentProtection"))

        with self.assertRaisesRegex(VerificationError, "protected Office document"):
            build_docx(protect)
        with self.assertRaisesRegex(VerificationError, "unexpected PDF generation state"):
            build_pdf(lambda c: c.setEncrypt("test-only"))
        with self.assertRaisesRegex(VerificationError, "protected Office document"):
            build_xlsx(lambda book: book.active.protection.enable())
        with self.assertRaisesRegex(VerificationError, "protected Office document"):
            build_xlsx(lambda book: setattr(book.security, "lockStructure", True))

    def test_readback_failure_emits_no_receipt_or_file(self):
        output = self.run_dir / "test.pdf"
        artifact = build_pdf(lambda c: c.drawString(72, 720, "Audit"))
        with patch.object(Path, "read_bytes", return_value=b"not the verified file"):
            with self.assertRaisesRegex(VerificationError, "delivery bytes differ"):
                artifact.save_new(output)
        self.assertFalse(output.exists())

    def test_simulated_connector_handoff_accepts_only_verified_bytes(self):
        staged = self.run_dir / "staged.pdf"
        receipt = build_pdf(lambda c: c.drawString(72, 720, "Flow fixture")).save_new(staged)

        def release_if_verified(data, staged_receipt):
            if (staged_receipt["status"] == "verified"
                    and hashlib.sha256(data).hexdigest() == staged_receipt["sha256"]):
                return data
            return None

        payload = staged.read_bytes()
        self.assertEqual(release_if_verified(payload, receipt), payload)
        self.assertIsNone(release_if_verified(payload + b"altered", receipt))
        self.assertIsNone(release_if_verified(payload, {**receipt, "status": "failed"}))


    def _core(self, path):
        core = ET.fromstring(ZipFile(path).read("docProps/core.xml"))
        ns = {"dc": "http://purl.org/dc/elements/1.1/", "dcterms": "http://purl.org/dc/terms/",
              "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"}
        get = lambda tag: core.findtext(tag, namespaces=ns)
        return {"creator": get("dc:creator"), "lmb": get("cp:lastModifiedBy"),
                "keywords": get("cp:keywords"), "created": get("dcterms:created"),
                "modified": get("dcterms:modified"), "description": get("dc:description")}

    def _custom(self, path):
        return {n.get("name"): n[0].text
                for n in ET.fromstring(ZipFile(path).read("docProps/custom.xml"))}

    def test_edit_keeps_author_and_tags_ai_edited(self):
        doc = Document()
        doc.add_paragraph("Original")
        doc.core_properties.author = "Jane Human"
        doc.core_properties.last_modified_by = "Jane Human"
        doc.core_properties.keywords = "budget"
        doc.core_properties.comments = "Human comment"
        doc.core_properties.created = datetime(2024, 5, 1, 9, 0, 0)
        source = self.run_dir / "source.docx"
        doc.save(source)
        before = source.read_bytes()
        out = self.run_dir / "edited.docx"
        receipt = edit_docx(source, lambda d: d.add_paragraph("AI addition")).save_new(out)
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual([p.text for p in Document(out).paragraphs], ["Original", "AI addition"])
        core = self._core(out)
        self.assertEqual(core["creator"], "Jane Human")
        self.assertEqual(core["lmb"], "AI")
        self.assertEqual(core["keywords"], "budget; AI-edited")
        self.assertEqual(core["description"], "Human comment")
        self.assertTrue(core["created"].startswith("2024-05-01"))
        self.assertTrue(core["modified"].startswith(str(datetime.now(timezone.utc).year)))
        self.assertEqual(self._custom(out), {"AI_Used": "true",
                                             "AI_Capability": "Copilot Studio document editing"})
        self.assertEqual(receipt["mode"], "edited")
        self.assertEqual(receipt["Author (unchanged)"], "Jane Human")

    def test_edit_pptx_and_xlsx_keep_author(self):
        ppt = Presentation()
        ppt.slides.add_slide(ppt.slide_layouts[6])
        ppt.core_properties.author = "Deck Owner"
        src = self.run_dir / "s.pptx"
        ppt.save(src)
        edit_pptx(src, lambda p: p.slides.add_slide(p.slide_layouts[6])).save_new(self.run_dir / "e.pptx")
        core = self._core(self.run_dir / "e.pptx")
        self.assertEqual((core["creator"], core["lmb"], core["keywords"]), ("Deck Owner", "AI", "AI-edited"))
        self.assertEqual(len(Presentation(self.run_dir / "e.pptx").slides), 2)

        from openpyxl import Workbook
        book = Workbook()
        book.active["A1"] = 1
        book.properties.creator = "Sheet Owner"
        src = self.run_dir / "s.xlsx"
        book.save(src)
        edit_xlsx(src, lambda b: b.active.__setitem__("A2", 2)).save_new(self.run_dir / "e.xlsx")
        core = self._core(self.run_dir / "e.xlsx")
        self.assertEqual((core["creator"], core["lmb"]), ("Sheet Owner", "AI"))
        self.assertEqual(load_workbook(self.run_dir / "e.xlsx").active["A2"].value, 2)

    def test_edit_of_ai_generated_file_keeps_both_tags(self):
        src = self.run_dir / "gen.docx"
        build_docx(lambda d: d.add_paragraph("x")).save_new(src)
        out = self.run_dir / "gen-edited.docx"
        edit_docx(src, lambda d: d.add_paragraph("y")).save_new(out)
        core = self._core(out)
        self.assertEqual(core["keywords"], "AI-generated; AI-edited")
        self.assertEqual(core["creator"], "AI")

    def test_edit_refuses_protected_labeled_and_risky_sources(self):
        doc = Document()
        doc.settings.element.append(OxmlElement("w:documentProtection"))
        protected = self.run_dir / "p.docx"
        doc.save(protected)
        with self.assertRaisesRegex(VerificationError, "protected"):
            edit_docx(protected, lambda d: None)
        labeled = self.run_dir / "l.xlsx"
        from openpyxl import Workbook
        book = Workbook()
        book.custom_doc_props.append(StringProperty(name="MSIP_Label_x_Enabled", value="true"))
        book.save(labeled)
        with self.assertRaisesRegex(VerificationError, "sensitivity"):
            edit_xlsx(labeled, lambda b: None)
        from openpyxl.chart import BarChart, Reference
        book = Workbook()
        book.active.append([1])
        chart = BarChart()
        chart.add_data(Reference(book.active, min_col=1, min_row=1, max_row=1))
        book.active.add_chart(chart, "C3")
        charted = self.run_dir / "c.xlsx"
        book.save(charted)
        with self.assertRaisesRegex(VerificationError, "could be lost"):
            edit_xlsx(charted, lambda b: None)
        notzip = self.run_dir / "enc.docx"
        notzip.write_bytes(b"\xd0\xcf\x11\xe0 encrypted")
        with self.assertRaises(VerificationError):
            edit_docx(notzip, lambda d: None)

    def test_edit_cleans_library_defaults_from_source(self):
        src = self.run_dir / "raw.docx"
        raw = Document()
        raw.add_paragraph("hello")
        raw.core_properties.keywords = "AI-generated"
        raw.save(src)
        out = self.run_dir / "raw-edited.docx"
        edit_docx(src, lambda d: d.add_paragraph("world")).save_new(out)
        core = self._core(out)
        self.assertEqual(core["description"], "Edited with AI by Copilot Studio")
        self.assertEqual((core["creator"], core["lmb"]), ("AI", "AI"))
        self.assertFalse(core["created"].startswith("2013"))
        self.assertEqual(core["keywords"], "AI-generated; AI-edited")
        ppt = Presentation()
        ppt.slides.add_slide(ppt.slide_layouts[6])
        psrc = self.run_dir / "raw.pptx"
        ppt.save(psrc)
        edit_pptx(psrc, lambda p: None).save_new(self.run_dir / "raw-edited.pptx")
        core = self._core(self.run_dir / "raw-edited.pptx")
        self.assertEqual(core["description"], "Edited with AI by Copilot Studio")
        self.assertFalse(core["created"].startswith("2013"))
        self.assertEqual((core["creator"], core["lmb"]), ("AI", "AI"))
        from openpyxl import Workbook
        book = Workbook()
        xsrc = self.run_dir / "raw.xlsx"
        book.save(xsrc)
        edit_xlsx(xsrc, lambda b: None).save_new(self.run_dir / "raw-edited.xlsx")
        core = self._core(self.run_dir / "raw-edited.xlsx")
        self.assertEqual((core["creator"], core["lmb"], core["description"]),
                         ("AI", "AI", "Edited with AI by Copilot Studio"))

    def test_generated_comment_on_every_file_type(self):
        for i, (builder, draw, ext) in enumerate((
            (build_docx, lambda d: d.add_paragraph("x"), ".docx"),
            (build_pptx, lambda p: p.slides.add_slide(p.slide_layouts[6]), ".pptx"),
            (build_xlsx, lambda b: b.active.append(["x"]), ".xlsx"),
        )):
            path = self.run_dir / f"c{i}{ext}"
            builder(draw).save_new(path)
            core = self._core(path)
            self.assertEqual(core["description"], "Generated with AI by Copilot Studio")
            self.assertEqual((core["creator"], core["lmb"]), ("AI", "AI"))
            self.assertFalse(core["created"].startswith("2013"))
        pdf = self.run_dir / "c.pdf"
        build_pdf(lambda c: c.drawString(72, 720, "x")).save_new(pdf)
        self.assertEqual(PdfReader(pdf).metadata["/Subject"], "Generated with AI by Copilot Studio")

    def test_edit_removes_ai_model_left_by_older_versions(self):
        for ext, make, edit in ((".docx", Document, edit_docx), (".pptx", Presentation, edit_pptx)):
            from openpyxl.packaging.custom import StringProperty as SP
            src = self.run_dir / f"old{ext}"
            make().save(src)
            # inject custom.xml the way the old skill wrote it
            import zipfile
            data = io.BytesIO()
            with zipfile.ZipFile(src) as zin, zipfile.ZipFile(data, "w") as zout:
                for n in zin.namelist():
                    b = zin.read(n)
                    if n == "_rels/.rels":
                        b = b.replace(b"</Relationships>", b'<Relationship Id="rIdX" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties" Target="docProps/custom.xml"/></Relationships>')
                    if n == "[Content_Types].xml":
                        b = b.replace(b"</Types>", b'<Override PartName="/docProps/custom.xml" ContentType="application/vnd.openxmlformats-officedocument.custom-properties+xml"/></Types>')
                    zout.writestr(n, b)
                zout.writestr("docProps/custom.xml", '<?xml version="1.0"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><property fmtid="{D5CDD505-2E9C-101B-9397-08002B2CF9AE}" pid="2" name="AI_Model"><vt:lpwstr>Unknown</vt:lpwstr></property><property fmtid="{D5CDD505-2E9C-101B-9397-08002B2CF9AE}" pid="3" name="AI_Model_Source"><vt:lpwstr>Unknown</vt:lpwstr></property><property fmtid="{D5CDD505-2E9C-101B-9397-08002B2CF9AE}" pid="4" name="Project"><vt:lpwstr>kept</vt:lpwstr></property></Properties>')
            src.write_bytes(data.getvalue())
            out = self.run_dir / f"old-edited{ext}"
            edit(src, lambda d: None).save_new(out)
            self.assertEqual(self._custom(out), {"Project": "kept", "AI_Used": "true",
                                                 "AI_Capability": "Copilot Studio document editing"})

    def test_edit_cannot_overwrite_source(self):
        src = self.run_dir / "same.docx"
        Document().save(src)
        with self.assertRaises(FileExistsError):
            edit_docx(src, lambda d: d.add_paragraph("x")).save_new(src)


if __name__ == "__main__":
    unittest.main()
