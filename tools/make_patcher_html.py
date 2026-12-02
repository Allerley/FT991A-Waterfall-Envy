#!/usr/bin/env python3
"""Builds Waterfall-Envy-Patcher.html: one self-contained page that applies the IPS patch(es)
in the browser (no install, no upload) and checks the SHA-256 of the input and the output.

  python3 -I make_patcher_html.py OUT.html  NAME:PATCH.ips:OUTPUT_SHA256:DESCRIPTION [...]
"""
import base64, sys, json
STOCK = "7df2119ce0d9b9074b1a0720bc20bf6f0189696884b2a8cc069fdf5104582fd4"

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Waterfall Envy patcher for FT-991A TFT firmware</title>
<style>
body{font:16px/1.45 system-ui,Segoe UI,Arial,sans-serif;max-width:640px;margin:24px auto;padding:0 16px;color:#222}
h1{font-size:22px} .step{border:1px solid #ccc;border-radius:8px;padding:12px 14px;margin:14px 0}
.step b{display:block;margin-bottom:6px} label{display:block;margin:6px 0;cursor:pointer}
button{font-size:17px;padding:10px 18px;border-radius:6px;border:0;background:#1a6fd1;color:#fff;cursor:pointer}
button:disabled{background:#999;cursor:default} #msg{margin-top:12px;padding:10px;border-radius:6px;display:none;white-space:pre-wrap}
.ok{background:#e3f6e3;border:1px solid #5a5} .bad{background:#fde4e4;border:1px solid #c55} small{color:#555}
</style>
<script data-goatcounter="https://ft991a-waterfall.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head><body>
<h1>Waterfall Envy patcher</h1>
<p>Makes the patched FT-991A display firmware from Yaesu's own file. It runs entirely in your browser: your firmware file is never uploaded and nothing needs installing.</p>
<p><small>Privacy: this page uses GoatCounter (no cookies, no personal data) to count visits and how many Lite, Full and Classic Spectrum files are made. Nothing else is sent, and never your file.</small></p>
<div class="step"><b>1. Pick a version</b><div id="versions"></div></div>
<div class="step"><b>2. Choose Yaesu's original file</b>
<input type="file" id="file" accept=".bin"><br><small>It is called <code>TFT_AH067M_V02-00.bin</code> and is inside Yaesu's FT-991A TFT update download.</small></div>
<div class="step"><b>3. Make the patched file</b><button id="go" disabled>Make patched file</button><div id="msg"></div></div>
<script>
const STOCK="__STOCK__";
const PATCHES=__PATCHES__;
function sha256(u8){const K=new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
let h=new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
const n=u8.length,total=((n+9+63)>>6)<<6,b=new Uint8Array(total);b.set(u8);b[n]=0x80;
const dv=new DataView(b.buffer);dv.setUint32(total-8,Math.floor(n/0x20000000));dv.setUint32(total-4,(n<<3)>>>0);
const w=new Uint32Array(64);
for(let o=0;o<total;o+=64){for(let i=0;i<16;i++)w[i]=dv.getUint32(o+4*i);
for(let i=16;i<64;i++){const a=w[i-15],c=w[i-2];const s0=((a>>>7)|(a<<25))^((a>>>18)|(a<<14))^(a>>>3);const s1=((c>>>17)|(c<<15))^((c>>>19)|(c<<13))^(c>>>10);w[i]=(w[i-16]+s0+w[i-7]+s1)|0}
let [a,bb,c,d,e,f,g,hh]=h;
for(let i=0;i<64;i++){const S1=((e>>>6)|(e<<26))^((e>>>11)|(e<<21))^((e>>>25)|(e<<7));const ch=(e&f)^(~e&g);const t1=(hh+S1+ch+K[i]+w[i])|0;
const S0=((a>>>2)|(a<<30))^((a>>>13)|(a<<19))^((a>>>22)|(a<<10));const mj=(a&bb)^(a&c)^(bb&c);const t2=(S0+mj)|0;
hh=g;g=f;f=e;e=(d+t1)|0;d=c;c=bb;bb=a;a=(t1+t2)|0}
h[0]=(h[0]+a)|0;h[1]=(h[1]+bb)|0;h[2]=(h[2]+c)|0;h[3]=(h[3]+d)|0;h[4]=(h[4]+e)|0;h[5]=(h[5]+f)|0;h[6]=(h[6]+g)|0;h[7]=(h[7]+hh)|0}
return Array.from(h,x=>(x>>>0).toString(16).padStart(8,"0")).join("")}
function applyIps(src,p){if(String.fromCharCode(...p.slice(0,5))!=="PATCH")throw new Error("bad patch");
const d=new Uint8Array(src);let i=5;
while(!(p[i]===0x45&&p[i+1]===0x4f&&p[i+2]===0x46)){const off=(p[i]<<16)|(p[i+1]<<8)|p[i+2],ln=(p[i+3]<<8)|p[i+4];i+=5;
if(ln===0){const rl=(p[i]<<8)|p[i+1];d.fill(p[i+2],off,off+rl);i+=3}else{d.set(p.subarray(i,i+ln),off);i+=ln}}
return d}
const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const vdiv=document.getElementById("versions"),go=document.getElementById("go"),msg=document.getElementById("msg"),file=document.getElementById("file");
PATCHES.forEach((p,i)=>{const l=document.createElement("label");l.innerHTML='<input type="radio" name="v" value="'+i+'"'+(i===0?" checked":"")+'> <b style="display:inline">'+p.name+'</b><br><small>'+p.desc+'</small>';vdiv.appendChild(l)});
function show(t,ok){msg.style.display="block";msg.className=ok?"ok":"bad";msg.textContent=t}
file.onchange=()=>{go.disabled=!file.files.length;msg.style.display="none"};
go.onclick=async()=>{try{
const v=PATCHES[+document.querySelector('input[name=v]:checked').value];
const buf=new Uint8Array(await file.files[0].arrayBuffer());
if(sha256(buf)!==STOCK){show("This is not Yaesu's original TFT_AH067M_V02-00.bin, so nothing was made.\nPlease use the file from Yaesu's FT-991A TFT update download.",false);return}
const out=applyIps(buf,b64(v.ips));
if(sha256(out)!==v.sha){show("The result did not check out, so nothing was saved. Please report this.",false);return}
try{window.goatcounter&&window.goatcounter.count({path:"patch-"+v.file.split("_").pop().replace(".bin","").toLowerCase(),title:"Patch made: "+v.name,event:true})}catch(e){}
const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([out]));a.download=v.file;document.body.appendChild(a);a.click();a.remove();
show("Done. Your file "+v.file+" has been downloaded and checked.\nNext: flash it with Yaesu's TFW tool as in the guide.",true)
}catch(e){show("Something went wrong: "+e.message,false)}};
</script></body></html>
"""

def main():
    out, specs = sys.argv[1], sys.argv[2:]
    if not specs: sys.exit(__doc__)
    patches = []
    for s in specs:
        name, ips, sha, desc = s.split(":", 3)
        patches.append({"name": name, "ips": base64.b64encode(open(ips, "rb").read()).decode(), "sha": sha,
                        "desc": desc, "file": "TFT_AH067M_V02-00_%s.bin" % name.replace(" ", "")})
    html = PAGE.replace("__STOCK__", STOCK).replace("__PATCHES__", json.dumps(patches))
    open(out, "w").write(html)
    print("wrote", out, len(html), "bytes")

main()
