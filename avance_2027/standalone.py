"""Bundle the complete gift into a single offline HTML file."""
from pathlib import Path
import base64,json,zipfile,re
ROOT=Path(__file__).resolve().parent.parent
archive=ROOT/'Para-Thomas-2027-Millon.zip'
target=ROOT/'Para-Thomas-Ano-Nuevo-2027.html'
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
main='Regalo-2027.html'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    content={name:z.read(name).decode('utf-8') for name in z.namelist() if name.endswith('.html')}
    links=set()
    for page in content.values():
        assert not re.search(r'<(?:script|img|link)\b[^>]+(?:src|href)=["\x27]https?:',page)
        for ref in re.findall(r'href="([^"]+)"',page):
            if not ref.startswith('#'): links.add(ref)
    notes={name:z.read(name).decode('utf-8') for name in sorted(links-set(content))}
    assert links<=set(content)|set(notes)
def enc(x): return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
bundle="""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Para Thomas · Año Nuevo 2027</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#092927;color:#fff4db;display:flex;flex-direction:column;height:100vh;height:100dvh;font:15px/1.5 system-ui,sans-serif}
nav{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-shrink:0;min-height:48px;padding:6px clamp(8px,2.1vw,36px);background:#0b302d;border-bottom:1px solid #39605a}
button{color:#ffd39b;border:0;background:none;font:500 clamp(13px,2.2vw,15px)/1.4 system-ui,sans-serif;padding:8px;cursor:pointer}
button:hover{text-decoration:underline;text-underline-offset:4px}button:focus-visible{outline:2px solid #ffd39b}
#save{margin-left:auto}#view,iframe{border:0;display:block;width:100%;height:100%;min-height:0}#view{flex:1;overflow:auto}
article{width:min(92%,900px);margin:2rem auto 6rem}article h1{font:normal clamp(22px,5vw,36px)/1.15 Georgia,serif;overflow-wrap:anywhere}
article pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.6 ui-monospace,monospace;tab-size:4}#back:disabled{opacity:.5;pointer-events:none}
@media(max-width:440px){nav{gap:0;padding:4px}button{padding:9px 5px}#save span{display:none}}
</style></head>
<body><nav aria-label="Navegar por el regalo">
<button id="back" type="button">← Atrás</button>
<button id="home" type="button">Tarjeta ♥</button>
<button id="save" type="button">Guardar <span>el </span>proyecto (.zip)</button>
</nav><main id="view"><noscript>Para explorar el regalo, abre este archivo en un navegador con JavaScript.</noscript></main>
<script type="application/octet-stream" id="archive">__ARCHIVE__</script>
<script>
const pages=__PAGES__,notes=__NOTES__,home='Regalo-2027.html',el=id=>document.getElementById(id);
function download(name,blob){
 const a=document.createElement('a'),url=URL.createObjectURL(blob);
 a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),60000);
}
function getArchive(){
 const bytes=atob(el('archive').textContent.trim()),arr=new Uint8Array(bytes.length);
 for(let i=0;i<bytes.length;i++)arr[i]=bytes.charCodeAt(i);
 return new Blob([arr],{type:'application/zip'});
}
el('save').onclick=()=>download('__NAME__',getArchive());
const own=(obj,name)=>Object.prototype.hasOwnProperty.call(obj,name);
const stack=[];
function show(name){
 const view=el('view');el('back').disabled=stack.length<2;
 view.replaceChildren();view.scrollTop=0;view.dataset.name=name;
 if(own(pages,name)){
  const frame=document.createElement('iframe');
  frame.title='Regalo para Thomas';
  frame.onload=()=>{
   const doc=frame.contentDocument;if(!doc)return;
   doc.addEventListener('click',event=>{
    const a=event.target.closest('a[href]');if(!a)return;
    const dest=a.getAttribute('href');
    if(own(pages,dest)||own(notes,dest)){event.preventDefault();navigate(dest)}
   });
   frame.title=doc.title||frame.title;
   view.dataset.ready=name;
  };
  frame.srcdoc=pages[name];view.appendChild(frame);
 }else{
  const area=document.createElement('article'),title=document.createElement('h1'),save=document.createElement('button'),text=document.createElement('pre');
  title.textContent=name;save.textContent='Guardar este archivo';text.textContent=notes[name];
  save.onclick=()=>download(name.split('/').pop(),new Blob([notes[name]],{type:'text/plain;charset=utf-8'}));
  area.append(title,save,text);view.appendChild(area);view.dataset.ready=name;
 }
}
function navigate(name){
 if(!own(pages,name)&&!own(notes,name))name=home;
 if(stack[stack.length-1]!==name)stack.push(name);
 el('view').dataset.ready='';show(name);
}
el('home').onclick=()=>navigate(home);
el('back').onclick=()=>{if(stack.length>1){stack.pop();el('view').dataset.ready='';show(stack[stack.length-1])}};
navigate(home);
</script></body></html>"""
bundle=(bundle.replace('__ARCHIVE__',base64.b64encode(archive.read_bytes()).decode('ascii'))
    .replace('__NAME__',archive.name).replace('__PAGES__',enc(content)).replace('__NOTES__',enc(notes)))
target.write_bytes(bundle.encode('utf-8'))
assert base64.b64decode(re.search(r'id="archive">([^<]+)<',bundle).group(1))==archive.read_bytes()
print(target.name,len(content),'pages',len(notes),'linked documents',target.stat().st_size,'bytes')
