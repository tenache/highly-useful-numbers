"""Test a disposable copy of the all-in-one gift in a temporary Chrome profile."""
import subprocess,tempfile,re
from pathlib import Path
if not __debug__: raise RuntimeError("Enable assertions (no -O).")
HERE=Path(__file__).resolve().parent
src=HERE/'Thomas-2027.html'
size=(HERE/'Thomas-2027.zip').stat().st_size
js="""<script>
function expect(x,m){if(!x)throw Error(m)}
async function ready(page) {
 for(let i=0;i<200;i++){
  if(el('view').dataset.ready===page){
   const f=document.querySelector('iframe');
   return f?f.contentDocument:document;
  }
  await new Promise(resolve=>setTimeout(resolve,25));
 }
 throw Error('wait for '+page+' got '+el('view').dataset.ready);
}
(async()=>{
 try{
  if(innerWidth<600){document.body.style.width='390px'}
  let d=await ready(home);
  function fit(doc,name){expect(doc.documentElement.scrollWidth<=doc.documentElement.clientWidth+1,'overflow '+name+' '+doc.documentElement.scrollWidth+' '+doc.documentElement.clientWidth)}
  fit(d,home);
  d.querySelector('a[href="HUN.html"]').click();
  d=await ready('HUN.html');fit(d,'HUN');
  expect(d.querySelector('#digits').textContent.length===961,'full integer');
  d.querySelector('#solve').click();
  expect(d.querySelector('#smallResult').textContent.includes('= 120'),'recovery');
  const keysH=d.querySelectorAll('#presets button');
  for(const [j,test] of ['0,003141','7,5972','49,9768','50,1011','90,5163','99,5080'].entries()){
    keysH[j].click();expect(d.querySelector('#prob').textContent.includes(test),'chance '+j+' '+d.querySelector('#prob').textContent);
  }
  expect(d.querySelector('#drift').textContent.includes('41,76'),'clock');
  const rate=d.querySelector('#rate');
  for(const opt of rate.options){
    rate.value=opt.value;rate.onchange();
    expect(d.querySelector('#exact').hidden===['2141','1000000000'].includes(opt.value),'rate '+opt.value);
  }
  d.querySelectorAll('details').forEach(t=>t.open=true);fit(d,'HUN details');
  el('home').click();d=await ready(home);
  d.querySelector('a[href="Tres.html"]').click();
  d=await ready('Tres.html');fit(d,'three');
  const keys=d.querySelectorAll('#powers button');
  expect(keys.length===24 && d.querySelectorAll('#sky i').length===337,'board');
  keys[0].click();keys[2].click();
  expect(d.querySelector('#count').textContent==='16 encendidas','pair');
  keys[13].click();expect(d.querySelectorAll('#sky .off').length===337,'solution');
  d.querySelector('#clear').click();
  expect(d.querySelectorAll('#sky .off').length===0,'clear');
  d.querySelector('#answer').click();expect(d.querySelectorAll('#sky .off').length===337,'hint');
  fit(d,'three solved');el('home').click();d=await ready(home);
  d.querySelector('a[href="Cambio.html"]').click();
  d=await ready('Cambio.html');fit(d,'trade');
  expect(d.querySelector('#pay').textContent==='72','before');
  d.querySelector('#trade').click();
  expect(d.querySelector('#pay').textContent==='60','after');
  d.querySelector('#big').click();fit(d,'big');
  expect(d.querySelector('#pay').textContent.includes('141.957.661'),'large base');
  d.querySelector('#trade').click();fit(d,'swap');
  expect(d.querySelector('#pay').textContent.includes('141.650.963'),'new prime');
  d.querySelector('#extra').click();
  expect(d.querySelector('#hits').textContent==='446.738','extra layer');
  d.querySelector('#extra').click();
  expect(d.querySelector('#hits').textContent==='446.721','one short');
  d.querySelector('a[href="avance_2027/layers/LOCAL.md"]').click();
  d=await ready('avance_2027/layers/LOCAL.md');
  expect(d.querySelector('pre').textContent.includes('frequentPair'),'new proof');
  el('home').click();d=await ready(home);
  d.querySelector('a[href="Capas.html"]').click();
  d=await ready('Capas.html');fit(d,'capas');
  expect(d.querySelectorAll('#grid span').length===14,'fourteen');
  d.querySelector('#next').click();
  expect(d.querySelectorAll('#grid .out').length===6,'six');
  for(let i=0;i<3;i++){d.querySelector('#next').click();expect(d.querySelectorAll('#grid .yes').length===8,'eight');}
  expect(d.querySelector('#label').textContent.includes('144'),'tie 144');
  d.querySelector('a[href="avance_2027/layers/SEPARATION.md"]').click();
  d=await ready('avance_2027/layers/SEPARATION.md');
  expect(d.querySelector('pre').textContent.includes('2,646'),'study');
  el('home').click();d=await ready(home);
  expect(d.querySelectorAll('#tiles span').length===14,'tiles');
  d.querySelector('#toggle').click();
  expect(d.querySelectorAll('#tiles .new').length===3,'swap');
  d.querySelector('a[href="Millon.html"]').click();
  d=await ready('Millon.html');fit(d,'Millon');
  expect(d.querySelectorAll('#deck button').length===17,'cards');
  for(const [i,b] of [...d.querySelectorAll('#deck button')].entries()){
   b.click();d.querySelector('#solve').click();
   expect(BigInt(d.querySelector('#rival').textContent)<BigInt(d.querySelector('#number').textContent),'rival'+i);
   fit(d,'case '+i);
  }
  expect(d.querySelector('#after').textContent==='5.967','tie');
  d.querySelector('a[href="hunlean/LcmTest.lean"]').click();
  d=await ready('hunlean/LcmTest.lean');
  expect(d.querySelector('pre').textContent.includes('theorem residualDvd'),'Lean file');
  el('back').click();d=await ready('Millon.html');
  d.querySelector('a[href="Los-107-Millon.html"]').click();
  d=await ready('Los-107-Millon.html');fit(d,'catalog');
  expect(d.querySelector('#value').textContent.length===961,'digits');
  d.querySelector('[data-index="1"]').click();
  expect(d.querySelector('#value').textContent==='1','first');
  d.querySelector('#last').click();expect(d.querySelector('#value').textContent.length===961,'last');
  d.querySelector('a[href="Siete-ramas.html"]').click();
  d=await ready('Siete-ramas.html');fit(d,'seven');
  d.querySelector('a[href="Para-Thomas.html"]').click();
  d=await ready('Para-Thomas.html');fit(d,'original');
  el('home').click();d=await ready(home);
  expect(getArchive().size===_SIZE_,'zip length');
  document.body.dataset.result='OK '+innerWidth;
 }catch(e){document.body.dataset.result='ERROR '+e.message;}
})();
</script>""".replace('_SIZE_',str(size))
with tempfile.TemporaryDirectory(dir=HERE,ignore_cleanup_errors=True) as tmp:
    path=Path(tmp)/'test.html'
    path.write_bytes(src.read_bytes().replace(b'</body></html>',js.encode()+b'</body></html>'))
    chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    for dims in ['1280,920','390,844']:
        args=[str(chrome),'--headless','--disable-gpu','--disable-background-networking','--disable-sync',
              '--no-first-run','--disable-default-apps','--disable-extensions','--disable-component-update',
              '--no-default-browser-check','--user-data-dir='+str(Path(tmp)/'profile'),
              '--window-size='+dims,'--virtual-time-budget=12000','--dump-dom',path.as_uri()]
        result=subprocess.run(args,capture_output=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
        flag=re.search(b'<body[^>]*data-result="([^"]+)"',result.stdout)
        print(dims,result.returncode,flag[1] if flag else 'unavailable',flush=True)
        if not flag: print(result.stderr.decode(errors='replace')[-600:])
        assert result.returncode==0 and flag and flag[1].startswith(b'OK')
