// Local smoke test for the three offline pages. Run with node from the project root.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
function documentFromPage(name,checks){
 const raw=fs.readFileSync(name,'utf8');
 function element(){return {dataset:{},children:[],style:{},setAttribute(k,v){this[k]=String(v)},appendChild(c){this.children.push(c)}}}
 const byId={},bands=[];
 for(const m of raw.matchAll(/<[^<>]+?\bid="([^"]+)"[^<>]*>/g)){
  assert(!byId[m[1]],m[1]);const x=byId[m[1]]=element();
  const v=m[0].match(/value="([^"]+)"/);if(v)x.value=v[1];
 }
 for(const m of raw.matchAll(/data-index="(\d+)"/g)){const x=element();x.dataset.index=m[1];bands.push(x)}
 const document={getElementById(id){assert(byId[id],id);return byId[id]},
  createElement:element,querySelectorAll:s=>s==='[data-index]'?bands:[]};
 const context={document,assert,console};
 const s=raw.match(/<script>([\s\S]+?)<\/script>/)[1];
 vm.runInNewContext(s+'\n'+checks,context,{filename:name,timeout:60000});
 console.log(name,'OK');
}
documentFromPage('Regalo-2027.html',[
 'assert.equal(original.length,14);assert.equal(rival.length,14);',
 'assert.equal(lost.join(), "840,1260,2520");assert.equal(won.join(),"48,240,720");',
 'byId("toggle").onclick();assert(swapped);byId("toggle").onclick();assert(!swapped);'
].join('\n'));
documentFromPage('Los-107-Millon.html',[
 'assert.equal(records.length,107);assert.equal(el("value").textContent.length,961);',
 'for(let i=1;i<=107;i++){go(i);assert.equal(el("value").textContent.length,records[i-1][0]);}',
 'el("prev").onclick();assert.equal(el("rank").textContent,106);el("next").onclick();assert.equal(el("rank").textContent,107);',
 'document.querySelectorAll("[data-index]")[0].onclick();assert.equal(el("value").textContent,"1");el("last").onclick();assert.equal(el("rank").textContent,107)'
].join('\n'));
documentFromPage('Millon.html',[
 'assert.equal(buttons.length,17);assert.equal(model.i,16);',
 'for(const [i,button] of buttons.entries()){button.onclick();const [idx,d,p,h,best,q,u,win,record,str]=examples[i];',
 'assert.equal(model.i,i);assert.equal(el("after").textContent,fmt(best));',
 'for(const other of [false,true]){el(other?"other":"prime").onclick();',
 'for(let j=1;j<(other?q:p);j++){el("u").value=j;el("u").oninput();',
 'assert.equal(el("rival").textContent,String(BigInt(str)/BigInt(other?q:p)*BigInt(j)));',
 'if(!other)assert(model.a[j]<h);}}',
 'el("solve").onclick();const n=BigInt(str),m=BigInt(el("rival").textContent);',
 'assert(m<n);assert.equal(HC.filter(v=>m%v===0n).length,win);assert(win>=h);',
 'assert.equal(el("after").textContent,fmt(win));el("reset").onclick();assert(!mode);}'
].join('\n'));
