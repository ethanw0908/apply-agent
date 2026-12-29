root=>{
const vis=e=>!!e.getClientRects().length && getComputedStyle(e).visibility!=='hidden' && !e.closest('[inert],[aria-hidden=true]'),
 norm=s=>(s||'').toLowerCase().replace(/[^a-z0-9é]+/g,' ').trim().replace(/ required$/,''),
 label=e=>{
 const l=[...(e.labels||[])].map(x=>{let c=x.cloneNode(true);c.querySelectorAll('select,input,textarea,button').forEach(y=>y.remove());return c.textContent.trim()}).join(' ');
 return norm(l||e.getAttribute('aria-label')||(e.getAttribute('aria-labelledby')||'').split(' ').map(i=>document.getElementById(i)?.innerText||'').join(' ').trim()||e.placeholder||e.name||e.id);
 },
 id=e=>{if(!e.__recruit6)e.__recruit6=crypto.randomUUID();e.setAttribute('data-r6',e.__recruit6);return e.__recruit6},
 excluded=e=>e.closest('nav,[role=navigation],[role=tablist],[role=progressbar],[role=search],[role=grid],header,[aria-current],.pagination,.calendar,.datepicker,.stepper,.carousel,[data-automation-id*="progress" i]'),
 controls=[...root.querySelectorAll('input,textarea,select,[role=combobox],button[aria-haspopup=listbox]')].filter(e=>vis(e)&&!excluded(e)&&!e.disabled&&!/^(hidden|submit|reset|search|password|file|image)$/.test(e.type)&&!e.querySelector('input:not([type=hidden]),textarea,select')),
 rows={},anchors=controls.filter(e=>/^(school or university|institution name|college or university|school|university|company|company name|employer|employer name|organization name|name of employer|name of company|school name|name of institution|language|language name|spoken language)$/.test(label(e))),
 edu=e=>/school|institution|college|university/.test(label(e));
for(const e of anchors){
 const kind=/language/.test(label(e))?'language':edu(e)?'education':'work';
 let best=null;
 for(let a=e.parentElement;a&&root.contains(a);a=a.parentElement){
   const inside=controls.filter(c=>a.contains(c));
   if(inside.filter(x=>anchors.includes(x)).length!==1)break;
   if(inside.some(c=>/^(first name|last name|email|phone number)$/.test(label(c))))break;
   if(!inside.some(c=>(kind==='language'?/^(listening|reading|writing|speaking|oral speaking|overall|proficiency|fluency|language proficiency|spoken proficiency|written proficiency)$/:edu(e)?/^(degree|degree type|degree earned|field of study)$/:/^(job title|position|title|position title|role description)$/).test(label(c))))continue;
   if(!edu(e)&&/previously worked for|contingent worker|employment eligibility|your workday id/i.test(a.innerText))break;
   if(!edu(e)&&/work email|most recent manager|dates of employment|assignment dates/i.test(a.innerText))break;
   if(best && (a===root||a.matches('form,main,[role=main]')||a.querySelector('footer,.form-actions,[class*=footer i]')))break;
   best=a;
 }
 if(best)rows[id(e)]={kind,box:best};
}
const fields=controls.map(e=>{
 let type=e.type;
 if(e.tagName!=='SELECT'&&e.matches('[role=combobox],[aria-haspopup=listbox]'))type='combo';
 const select=type==='select-one', options=select?[...e.options].filter(o=>!o.disabled&&o.value.trim()).map(o=>[o.index,o.text.trim()]):[];
 let value=select?e.selectedOptions[0]?.text||'':type==='combo'?(e.tagName==='INPUT'?e.value:e.innerText||e.value)||'':e.value||'';
 if(select&&!e.value||(select||type==='combo')&&/^[-–\s]*(please )?(select|choose)(\b|$)/i.test(value.trim()))value='';
 if(type==='checkbox'||type==='radio')value=e.checked?'checked':'';
 const row=Object.keys(rows).find(k=>rows[k].box.contains(e))||'';
 const fs=e.closest('fieldset,[role=radiogroup]');
 const legend=norm(fs?.querySelector('legend')?.innerText||fs?.getAttribute('aria-label'));
 return {id:id(e),key:label(e),legend,type,radioName:type==='radio'?e.name:'',value:value.trim(),row,options,required:e.required||e.getAttribute('aria-required')==='true'||(type==='radio'&&fs?.getAttribute('aria-required')==='true'),
 invalid:!!(e.willValidate&&!e.validity.valid||e.getAttribute('aria-invalid')==='true'),readonly:!!e.readOnly};
});
const buttons=[...root.querySelectorAll('button,input[type=submit],input[type=button],[role=button],a[href]')].filter(e=>vis(e)&&!excluded(e));
const actions=buttons.map(e=>{
 const text=(e.innerText||e.value||e.getAttribute('aria-label')||e.title||'').trim().replace(/\s+/g,' ');
 const meta=[text,e.title,e.getAttribute('aria-label'),e.getAttribute('data-automation-id'),e.getAttribute('formaction')].join(' ');
 const row=Object.keys(rows).find(k=>rows[k].box.contains(e))||'';
 const native=e.matches('button,input[type=submit],input[type=button]');
 const lower=!controls.length||e.getBoundingClientRect().top>=controls.at(-1).getBoundingClientRect().top;
 const footer=!!e.closest('footer,.form-actions,[class*=footer i],[data-automation-id*=footer i]');
 const safe=native&&(!row||footer)&&!/calendar|month|carousel|pagination|slide|progress|date picker|submit application|finish|finalize|certify|pay now/i.test(meta);
 return {id:id(e),text,row,enabled:!e.disabled&&e.getAttribute('aria-disabled')!=='true',
 score:safe&&(lower||footer)?1+Number(lower)+2*Number(footer)+Number(!!e.form):0,
 removable:native&&e.type==='button',final:/^(submit|finish|send application|apply and submit|complete application|submit my application|submit your application|submit this application|submit application|apply now|apply)$/i.test(text)||/submit application|final submit/i.test(meta)};
});
for(const [k,r] of Object.entries(rows)){
 const a=r.box;
 r.blank=fields.filter(f=>f.row===k).every(f=>!f.value)&&
 !a.querySelector('[contenteditable=true],iframe,[role=checkbox],input[type=file]')&&
 [...a.querySelectorAll('input,textarea,select')].every(e=>e.type==='hidden'?!e.value:vis(e)&&!e.disabled&&controls.includes(e));
 delete r.box;
}
const errors=[...root.querySelectorAll('[role=alert],.error-message,[data-automation-id*=error i],.invalid-feedback')].filter(vis).map(e=>e.innerText.trim().slice(0,160)).filter(Boolean);
const heading=[...document.querySelectorAll('h1,h2,h3,[aria-current=step]')].filter(vis).map(e=>e.innerText.slice(0,100)).join('|');

for(const [i,f] of fields.entries()){
 const e=controls[i];
 const labels=Array.from(e.labels||[],l=>{const x=l.cloneNode(true);x.querySelectorAll('select,input,button,textarea').forEach(y=>y.remove());return x.textContent.trim()});
 labels.push(e.getAttribute('aria-label')||'');
 if(labels.some(x=>/\b(optional|not required|voluntary)\b/i.test(x)))f.required=false;
 else if(e.getAttribute('aria-required')!=='false'&&labels.some(x=>/^\s*\*|\*\s*$|\(required\)$/i.test(x)))f.required=true;
 if(!f.required&&!f.value&&!e.required&&!e.validity?.customError){
   f.invalid=false;
   for(let j=errors.length-1;j>=0;j--)if(f.key&&norm(errors[j])===f.key&&errors[j].trim().toLowerCase()===f.key)errors.splice(j,1);
 }
}
return {fields,rows,actions,errors,heading}
}
