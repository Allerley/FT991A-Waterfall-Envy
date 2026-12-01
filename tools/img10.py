"""Type-10 (row-RLE) image codec for the FT-991A TFT firmware."""
def decode10(data, w, h, base=0):
    """data: bytes starting at the row-offset table. returns list of rows (list of u16 or None for empty rows)."""
    rows=[]
    offs=[int.from_bytes(data[2*i:2*i+2],'big') for i in range(h)]
    for r in range(h):
        o=offs[r]
        if o==0x00ff and r<h and (r==0 or True) and False: pass
        px=[]; 
        if offs[r]==0x00ff:           # empty (fully transparent) row marker
            rows.append(None); continue
        while len(px)<w:
            b=data[o]; o+=1
            if b&0x80:
                n=b&0x7f; v=int.from_bytes(data[o:o+2],'big'); o+=2; px+= [v]*n
            else:
                for _ in range(b):
                    px.append(int.from_bytes(data[o:o+2],'big')); o+=2
        if len(px)!=w: raise ValueError('row %d width %d'%(r,len(px)))
        rows.append(px)
    return rows
def enc_row(px):
    out=bytearray(); i=0; n=len(px); lit=[]
    def flush():
        nonlocal lit
        while lit:
            chunk=lit[:127]; lit=lit[127:]
            out.append(len(chunk))
            for v in chunk: out.extend(v.to_bytes(2,'big'))
    while i<n:
        j=i
        while j<n and px[j]==px[i] and j-i<127: j+=1
        run=j-i
        if run>=3:
            flush(); out.append(0x80|run); out.extend(px[i].to_bytes(2,'big')); i=j
        else:
            lit+=px[i:j]; i=j
    flush()
    out.append(0)            # end-of-row terminator (present in every factory row)
    return bytes(out)
def encode10(rows):
    h=len(rows); body=[]; offs=[]; pos=2*h
    for r in rows:
        if r is None: offs.append(0x00ff); body.append(b''); continue
        if pos==0x00ff:               # 0x00FF is the empty-row marker: never let a real row start there
            body.append(b'\x00'); pos+=1
        e=enc_row(r); offs.append(pos); body.append(e); pos+=len(e)
    tab=b''.join(o.to_bytes(2,'big') for o in offs)
    return tab+b''.join(body)
