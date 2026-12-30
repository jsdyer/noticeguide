import {decodeNotice,reportText,EXAMPLE,REFERENCES,REVIEWED,MAX_INPUT} from './model.mjs';

const $=id=>document.getElementById(id);
let result=null;
let revision=0;

function el(tag,text,cls){
  const n=document.createElement(tag);
  n.textContent=text;
  if(cls)n.className=cls;
  return n;
}

function resetReview(){
  revision++;
  result=null;
  for(const id of ['fields','flags','identifiers'])$(id).replaceChildren();
  $('results').hidden=true;
  $('link-warning').hidden=true;
  $('export').disabled=true;
}

function decode(){
  resetReview();
  try{
    result=decodeNotice($('input').value);
  }catch(e){
    $('status').textContent=e.message;
    return;
  }
  for(const f of result.fields){
    const card=el('article','','field');
    card.append(el('h3',f.label),
      el('p',f.values.join('\n')||'Not automatically found',f.values.length?'value':'muted'),
      el('p',f.meaning,'small'));
    $('fields').append(card);
  }
  $('link-warning').hidden=!result.urls.length &&
    !result.flags.some(f=>/settlement|payment|personal information/i.test(f.kind));
  if(!result.flags.length){
    $('flags').append(el('p','No matching phrase found. This cannot establish whether the notice complies. The reader never opens links.'));
  }
  for(const f of result.flags){
    const n=el('article','','flag');
    n.append(el('h3',f.kind),el('blockquote',f.evidence),
      el('p','Check the original context. Automated phrase matching can be wrong.','small'));
    $('flags').append(n);
  }
  for(const [title,values]of [['IP addresses',result.ipv4],['Date-like text',result.timestamps],['Links found (not opened)',result.urls]]){
    const d=el('div');
    d.append(el('h3',title),el('p',values.join('\n')||'None automatically found','value'));
    $('identifiers').append(d);
  }
  $('results').hidden=false;
  $('status').textContent=`Reviewed ${result.characters.toLocaleString()} characters locally. ${result.flags.length} phrase or link match${result.flags.length===1?'':'es'} to inspect.`;
  $('export').disabled=false;
  $('status').focus();
}

$('analyse').addEventListener('click',decode);
$('sample').addEventListener('click',()=>{
  $('input').value=EXAMPLE;
  $('file').value='';
  decode();
});
$('input').addEventListener('input',()=>{
  if(result||$('file').value)resetReview();
  $('file').value='';
  $('status').textContent='Choose Review locally to check this text.';
});
$('clear').addEventListener('click',()=>{
  $('input').value='';
  $('file').value='';
  resetReview();
  $('status').textContent='Cleared this tab.';
});
$('file').addEventListener('change',async()=>{
  const file=$('file').files[0];
  if(!file)return;
  resetReview();
  const pending=revision;
  if(file.size>MAX_INPUT){
    $('status').textContent='Choose a plain-text file under 250 KB.';
    return;
  }
  let text;
  try{
    text=await file.text();
  }catch{
    if(pending===revision)$('status').textContent='Could not read this file. Paste the readable text instead.';
    return;
  }
  // A cleared or replaced file must never put its contents back on the page.
  if(pending!==revision)return;
  if(text.includes('\0')){
    $('status').textContent='This looks like a binary file. Paste the readable notice text instead.';
    return;
  }
  $('input').value=text;
  decode();
});
$('export').addEventListener('click',()=>{
  if(!result)return;
  const url=URL.createObjectURL(new Blob([reportText(result)],{type:'text/plain;charset=utf-8'}));
  const a=el('a','');
  a.href=url;
  a.download='noticeguide-local-review.txt';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
});
for(const r of REFERENCES){
  const li=el('li','');
  const a=el('a',r.title);
  a.href=r.url;
  a.rel='noreferrer';
  li.append(a);
  $('references').append(li);
}
$('reviewed').textContent=REVIEWED;
