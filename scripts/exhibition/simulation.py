"""Project all CMYK previews via one print condition. Never tag a production banner as coated paper."""
from artwork import AS,pdf,json,check
def profile(doc):
    with pdf.open(AS/'originals'/json.loads((AS/'sources.json').read_text())['product']['name']) as original:
        oi=int(original.xref_get_key(original.pdf_catalog(),'OutputIntents')[1][1:].split()[0])
        pf=int(original.xref_get_key(oi,'DestOutputProfile')[1].split()[0])
        x=doc.get_new_xref();doc.update_object(x,'<< /N 4 >>');doc.update_stream(x,original.xref_stream(pf))
        y=doc.get_new_xref();doc.update_object(y,f'<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (FOGRA39) /DestOutputProfile {x} 0 R >>')
        doc.xref_set_key(doc.pdf_catalog(),'OutputIntents',f'[{y} 0 R]')
def render(doc,i,scale):
    if doc.xref_get_key(doc.pdf_catalog(),'OutputIntents')[0]=='null':
        with pdf.open(stream=doc.tobytes(),filetype='pdf') as view:
            profile(view)
            with pdf.open(stream=view.tobytes(),filetype='pdf') as tmp:return render(tmp,i,scale)
    p=doc[i]
    return p.get_pixmap(matrix=pdf.Matrix(scale,scale),clip=p.trimbox)
