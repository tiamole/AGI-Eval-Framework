import fitz
import pathlib

base = pathlib.Path(r'c:\Users\feyij\OneDrive - University of Georgia\Documents\AAA Projects Folder\AGI Eval Framework')
for i in [1, 2, 3]:
    pdf_path = base / f'Cognitive Psychology_{i}.pdf'
    doc = fitz.open(str(pdf_path))
    out = base / f'_cp{i}_text.txt'
    with open(out, 'w', encoding='utf-8') as f:
        for page in doc:
            f.write(page.get_text())
            f.write('\n---PAGE_BREAK---\n')
    doc.close()
    print(f'Extracted {pdf_path.name} -> {out.name} ({out.stat().st_size} bytes)')
