#!/bin/sh
# Builds paper_v3.pdf and paper_v3.docx from paper_v3.md in the SSAC Word-template format
# (Cambria 11pt, single spaced, 11pt after paragraphs, 1in sides / 1.1in top / 1.2in bottom).
# The .docx is the submission file (styles come from reference_ssac.docx, built from ssac_template.docx).
# The .pdf is a LaTeX approximation for reading; it uses Cambria if installed, otherwise Times New Roman.
# Needs pandoc and xelatex. Run from anywhere.
cd "$(dirname "$0")" || exit 1
TMP=$(mktemp -d)
python3 make_reference.py >/dev/null
# --- Word ---
python3 prep_md.py docx paper_v3.md "$TMP/p_docx.md"
pandoc "$TMP/p_docx.md" --citeproc --bibliography=references.bib --resource-path=.:.. \
  --shift-heading-level-by=-1 --reference-doc=reference_ssac.docx -o paper_v3.docx
python3 -I - <<'PY'
import zipfile, shutil, re
src="paper_v3.docx"; tmp="paper_v3_tmp.docx"
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        data=zi.read(it.filename)
        if it.filename=="word/document.xml":   # table cells: smaller 'Table Text' style
            data=re.sub(rb"<w:tbl>.*?</w:tbl>",lambda m:m.group(0).replace(b'w:val="Compact"',b'w:val="TableText"'),data,flags=re.S)
        if it.filename=="docProps/core.xml":
            data=re.sub(rb"<dc:creator>.*?</dc:creator>",b"<dc:creator></dc:creator>",data)
            data=re.sub(rb"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>",b"",data)
        zo.writestr(it,data)
shutil.move(tmp,src)
PY
# --- PDF ---
FONT="Times New Roman"; fc-list 2>/dev/null | grep -qi cambria && FONT="Cambria"
python3 prep_md.py tex paper_v3.md "$TMP/p_tex.md"
pandoc "$TMP/p_tex.md" --citeproc --bibliography=references.bib --resource-path=.:.. -s \
  -V geometry:top=1.1in,bottom=1.2in,left=1in,right=1in -V fontsize=11pt -V mainfont="$FONT" \
  -H ssac_header.tex -o "$TMP/paper_v3.tex"
cp ../output/figures/*.png "$TMP"/
sed -i.bak 's#\.\./output/figures/##g' "$TMP/paper_v3.tex"
( cd "$TMP" && xelatex -interaction=nonstopmode paper_v3.tex >/dev/null 2>&1; xelatex -interaction=nonstopmode paper_v3.tex >/dev/null 2>&1 )
cp "$TMP/paper_v3.pdf" paper_v3.pdf
echo built
