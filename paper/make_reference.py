"""Builds reference_ssac.docx (styles for pandoc) from the organisers' Word template ssac_template.docx.
Template rules: Cambria 11pt, single spaced, 11pt after paragraph; margins 1in sides, 1.1in top, 1.2in bottom
(page setup and the page-number footer are inherited from the template itself)."""
import re, zipfile, shutil, sys
src, dst = "ssac_template.docx", "reference_ssac.docx"
F = '<w:rFonts w:ascii="Cambria" w:hAnsi="Cambria" w:cs="Cambria" w:eastAsia="Cambria"/>'
def P(sid, name, based="Normal", nxt=None, ppr="", rpr="", extra=""):
    return (f'<w:style w:type="paragraph" w:customStyle="{1 if extra=="custom" else 0}" w:styleId="{sid}"><w:name w:val="{name}"/><w:basedOn w:val="{based}"/>'
            + (f'<w:next w:val="{nxt}"/>' if nxt else "") + '<w:qFormat/>'
            + (f'<w:pPr>{ppr}</w:pPr>' if ppr else "") + (f'<w:rPr>{rpr}</w:rPr>' if rpr else "") + '</w:style>')
def sz(n): return f'<w:sz w:val="{n}"/><w:szCs w:val="{n}"/>'
styles = [
 P("BodyText","Body Text",nxt="BodyText"), P("FirstParagraph","First Paragraph","BodyText",nxt="BodyText"),
 P("Compact","Compact","BodyText",ppr='<w:spacing w:after="60"/>'),
 P("Title","Title",nxt="BodyText",ppr='<w:keepNext/><w:spacing w:before="0" w:after="240"/><w:jc w:val="center"/>',rpr="<w:b/>"+sz(36)),
 P("Track","Track",ppr='<w:spacing w:after="0"/><w:jc w:val="center"/>',rpr=sz(28),extra="custom"),
 P("Heading1","heading 1",nxt="BodyText",ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="280" w:after="140"/><w:outlineLvl w:val="0"/>',rpr="<w:b/>"+sz(32)),
 P("Heading2","heading 2",nxt="BodyText",ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="200" w:after="110"/><w:outlineLvl w:val="1"/>',rpr="<w:b/>"+sz(24)),
 P("Heading3","heading 3",nxt="BodyText",ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="160" w:after="110"/><w:outlineLvl w:val="2"/>',rpr="<w:b/>"+sz(24)),
 P("Heading4","heading 4",nxt="BodyText",ppr='<w:keepNext/><w:keepLines/><w:spacing w:before="160" w:after="110"/><w:outlineLvl w:val="3"/>',rpr="<w:b/>"+sz(22)),
 P("ImageCaption","Image Caption",ppr='<w:spacing w:before="60" w:after="220"/>',rpr=sz(20)),
 P("TableCaption","Table Caption",ppr='<w:keepNext/><w:spacing w:before="60" w:after="110"/>',rpr="<w:b/>"+sz(22)),
 P("Caption","caption",ppr='<w:spacing w:after="220"/>',rpr=sz(20)),
 P("Figure","Figure",ppr='<w:spacing w:after="60"/>'), P("CaptionedFigure","Captioned Figure","Figure",ppr='<w:keepNext/>'),
 P("TableText","Table Text",ppr='<w:spacing w:before="20" w:after="20"/>',rpr=sz(17),extra="custom"),
 P("Bibliography","Bibliography",ppr='<w:spacing w:after="110"/>'),
 P("BlockText","Block Text",ppr='<w:spacing w:after="220"/><w:ind w:left="480" w:right="480"/>'),
 P("SourceCode","Source Code",ppr='<w:spacing w:after="120"/>',rpr='<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/>'+sz(18)),
 '<w:style w:type="character" w:customStyle="1" w:styleId="VerbatimChar"><w:name w:val="Verbatim Char"/><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/></w:rPr></w:style>',
 '<w:style w:type="table" w:customStyle="1" w:styleId="Table"><w:name w:val="Table"/><w:basedOn w:val="TableNormal"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders></w:tblPr><w:tblStylePr w:type="firstRow"><w:rPr><w:b/></w:rPr><w:tcPr><w:tcBorders><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders></w:tcPr></w:tblStylePr></w:style>',
]
z = zipfile.ZipFile(src); out = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
for it in z.infolist():
    d = z.read(it.filename)
    if it.filename == "word/styles.xml":
        s = d.decode("utf8")
        s = re.sub(r'<w:rPrDefault>.*?</w:rPrDefault>', f'<w:rPrDefault><w:rPr>{F}{sz(22)}<w:lang w:val="en-US" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>', s, flags=re.S)
        s = s.replace('<w:pPrDefault/>', '<w:pPrDefault><w:pPr><w:spacing w:after="220" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault>')
        for sid in ("Heading1","Heading2","Heading3","Heading4","Title","BodyText","FirstParagraph","Compact","Caption","Bibliography","BlockText","SourceCode"):
            s = re.sub(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % sid, "", s, flags=re.S)
        s = s.replace("</w:styles>", "".join(styles) + "</w:styles>")
        s = re.sub(r'(<w:style w:type="paragraph" w:styleId="FootnoteText">.*?)(</w:style>)', r'\1<w:pPr><w:spacing w:after="0"/></w:pPr><w:rPr>' + sz(22) + r'</w:rPr>\2', s, flags=re.S)
        d = s.encode("utf8")
    if it.filename == "word/document.xml":
        s = d.decode("utf8"); i = s.find("<w:body>"); j = s.rfind("<w:sectPr")
        d = (s[:i] + "<w:body><w:p/>" + s[j:]).encode("utf8")
    out.writestr(it, d)
out.close(); print("reference_ssac.docx written")
