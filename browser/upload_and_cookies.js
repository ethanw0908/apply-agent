()=>{
 const visible=e=>!!e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('[inert],[aria-hidden=true]');
 const trim=s=>(s||'').replace(/\s+/g,' ').trim().slice(0,190);
 const items=[],roots=[document],all=sel=>roots.flatMap(r=>[...r.querySelectorAll(sel)]);
 for(const r of roots)for(const n of r.querySelectorAll('*'))if(n.shadowRoot)roots.push(n.shadowRoot);
 const resume=/r[eé]sum[eé]|\bcv\b|curriculum vitae/i;
 const cookies=/\bcookies?\b|onetrust|cookiebot|didomi|trustarc|cookieconsent|cookie[-_]?banner/i;
 const foreign=/cover.?letter|transcript|passport|identification|certificate|portfolio|supporting.document|photo|avatar|reference letter|other attachment|job alert|talent community|subscribe|newsletter|artwork|writing sample|other document|government id|personal statement|proof of|identity document|licen[cs]e|headshot/i;
 const tag=e=>{
   if(!e.__portal81)e.__portal81=crypto.randomUUID();
   e.setAttribute('data-r81',e.__portal81);
   return e.__portal81;
 };
 for(const e of all('button,[role=button],a[href],input[type=button],input[type=submit],input[type=file]')){
   const file=e.matches('input[type=file]');
   if(!file&&!visible(e))continue;
   if(e.matches(':disabled,[aria-disabled=true]')||e.closest('[inert],template'))continue;
   const labels=Array.from(e.labels||[],l=>l.innerText||l.textContent).join(' ');
   const text=trim(file?labels:(e.innerText||e.value));
   const labelled=(e.getAttribute('aria-labelledby')||'').split(/\s+/).filter(Boolean).map(id=>e.getRootNode().getElementById(id)?.textContent||'').join(' ');
   const aria=trim(e.getAttribute('aria-label')||labelled||e.title||'');
   const meta=trim([e.name,e.id,e.getAttribute('data-automation-id'),e.getAttribute('data-testid')].join(' ').replace(/[_-]/g,' '));
   const label=trim(text||aria||meta);
   let context='',cookie=false,selected=false,unrelated=false;
   const explicit=trim([label,aria,meta].join(' '));
   const unsafe=foreign.test(explicit);
   for(let a=e.parentElement,i=0;a&&a!==document.body&&i<7;a=a.parentElement,i++){
     const m=[a.id,a.className,a.getAttribute('aria-label')].join(' ');
     const near=(a.innerText||a.textContent||'').trim();
     if(near.length<1200&&/join (?:our |the )?talent|talent community|job alert|newsletter/i.test(near))unrelated=true;
     if(i<3&&near.length<250&&foreign.test(near)&&!resume.test(explicit))unrelated=true;
     // innerText can join adjacent text and button labels, e.g. "cookiesAccept all".
     const pos=!file&&text?near.lastIndexOf(text):-1;
     const banner=pos<0?near:near.slice(0,pos)+' '+text+' '+near.slice(pos+text.length);
     if(!a.matches('form,main')&&near.length<4500&&(cookies.test(m)||cookies.test(banner))&&
       (cookies.test(m)||a.matches('dialog,[role=dialog],[role=alertdialog],[role=banner]')||getComputedStyle(a).position==='fixed'||/we (?:use|utili[sz]e) cookies|use of cookies|cookie (?:consent|preferences)|allow cookies/i.test(banner))&&
       !/\bterms\b|application consent|marketing emails|candidate agreement/i.test(banner)&&
       !a.querySelector('input[type=password],input[type=email],input[type=file],textarea'))cookie=true;
     if(!context&&near.length<420&&resume.test(near)&&!/resume (?:my |your )?application/i.test(near)&&!foreign.test(near)&&
        !a.matches('main,body')&&a.querySelectorAll('input[type=file]').length<=1&&!a.querySelector('input[type=email],input[type=password],textarea')){
        context='resume';
        selected=!!a.querySelector('input[type=file]')?.files?.length;
     }
   }
   if(!file&&(/(?:accept|allow|enable) (?:all )?cookies/i.test(explicit)||/onetrust.accept|cookiebot.*allow/i.test(meta)))cookie=true;
   const confirm=selected&&e.matches('button[type=button],input[type=button]')&&/^(upload|attach|submit) (?:my |the )?(?:r[eé]sum[eé]|cv|file)$|^(upload|attach)$/i.test(label)&&!/(application|apply|final|certif|agree)/i.test(aria+' '+meta);
   const safeForm=!e.form||new URL(e.form.action||location.href,location.href).origin===location.origin;
   const resumeLink=e.matches('a[href]')&&/autofill (?:with|from) (?:resume|résumé|cv)/i.test(label)&&new URL(e.href,location.href).origin===location.origin;
   const safeLink=resumeLink||!e.matches('a[href]')||e.getAttribute('href').startsWith('#')||!e.getAttribute('href');
   const safe=safeForm&&safeLink&&!unsafe&&!unrelated&&(!file&&!confirm?!(/submit|send application|certif|signature|terms of use|privacy policy|sign up|linkedin|one.click|apply now|talent community/i.test(explicit)):true);
   let kind='';
   if(cookie&&!file)kind='cookie';
   else if(confirm)kind='attach';
   else if(file&&(resume.test(explicit)||context))kind='file';
   else if(!file&&(resume.test(explicit)||context)){
     if(/auto.?fill|populate|parse|extract|import|build (?:my |your )?(?:profile|application)/i.test(explicit))kind='autofill';
     else if(/upload|attach|choose|select|browse|pick (a )?file|add (a )?(resume|résumé|cv)/i.test(label+' '+aria))kind='picker';
   }
   if(!kind)continue;
   if(kind!=='cookie'&&!file&&/government id|personal statement|other document|transcript|job alert|privacy|permission|agreement|certify|consent/i.test(aria+' '+label))continue;
   if((kind==='picker'||kind==='autofill')&&e.form&&e.type==='submit')continue;
   if(kind==='cookie'&&e.form&&e.type==='submit'&&!cookies.test([e.form.id,e.form.className].join(' ')))continue;
   if(!file&&/reject|decline|manage|preferences|customi[sz]e|necessary only|essential only|settings|do not|opt out|deny|sign in|withdraw|remove|delete|cancel|replace|download/i.test(label+' '+aria))continue;
   items.push({kind,id:tag(e),label,context,cookie,safe,meta:trim(aria+' '+meta),accept:file?e.accept:'',
     files:file?Array.from(e.files,x=>x.name):[],native:file&&!!e.form&&e.form.enctype==='multipart/form-data',
     required:!!e.required||e.getAttribute('aria-required')==='true'});
 }
 const status=all('[role=status],[role=alert],output,[aria-live],.error-message,[class*=file-name i],[class*=filename i],[data-automation-id*=file i],[class*=upload i]').filter(visible).map(n=>n.innerText||'').join(' ');
 const whole=document.body?.innerText||'';
 const signals=[...whole.matchAll(/(?:^|\n)\s*(?:Candidate_)?resume\.pdf\s*(?=\n|$)|(?:successfully uploaded|upload failed|upload complete|resume attached|résumé attached|file too large|invalid file type|unsupported file type|could not upload|unable to upload|failed to parse|error uploading)/ig)].map(x=>x[0]);
 // Record structure only. A filename often disappears when the portal replaces the upload step.
 const personalForm=all('main,form,[role=main],[role=form],[role=dialog],[data-automation-id="jobApplicationPage"],[data-automation-id="applicationForm"]').some(panel=>{
   if(!visible(panel)||!/\b(my information|personal information|personal details|contact information)\b/i.test(panel.innerText))return false;
   if(panel.querySelectorAll('input[type=password],input[type=file][required],input[type=file][aria-required=true]').length)return false;
   return [...panel.querySelectorAll('input:not([type=hidden]):not(:disabled)')].some(input=>{
     const names=[input.getAttribute('aria-label'),input.getAttribute('autocomplete'),...Array.from(input.labels||[],l=>l.innerText)];
     return visible(input)&&names.some(name=>/^(?:(?:legal )?(?:first|last|given|family)[ -]name|email(?: address)?|phone number|tel)\s*[*:]?$/i.test((name||'').trim()));
   });
 });
 return {items,personalForm,status:signals.join(' ')+' '+status.slice(0,1500),busy:all('[aria-busy=true],[role=progressbar]:not([aria-valuenow]),[class*=upload i] [role=progressbar]:not([aria-valuenow="100"]),progress:not([value]),[class*=spinner i]').some(visible)||/\b(uploading|parsing|processing)\b/i.test(status)};
}
