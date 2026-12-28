e=>{
 if(e.matches?.(':disabled,[aria-disabled=true]')||(e.getClientRects&&(!e.getClientRects().length||getComputedStyle(e).visibility==='hidden')))return null;
 const form=e.form||e.closest('form');
 const meta=[e.innerText,e.value,e.getAttribute('aria-label'),e.title,e.getAttribute('data-automation-id')].filter(Boolean);
 if(!meta.some(t=>/apply|application/i.test(t)))return null;
 const danger=/submit|easy.apply|quick.apply|apply.with|one.click|withdraw|already.applied|save.job|linkedin|newsletter|job.alert/i;
 if(danger.test(meta.join(' '))||e.closest('nav,[role=navigation],[aria-disabled=true],[inert]'))return null;
 if(form&&(form.querySelector('textarea,select,input:not([type=hidden],[type=button],[type=submit],[type=search])')||
   (e.type==='submit'&&(form.method.toLowerCase()!=='get'||!form.action))))return null;
 if(e.closest('[role=dialog],dialog')?.querySelector('input[type=password],input[type=email],textarea'))return null;
 const href=e.closest('a[href]')?.href||e.getAttribute('data-apply-url')||'';
 const job=e.closest('[data-job-id],[data-requisition-id]')?.dataset;
 const scope=e.closest('main,[role=main]');
 const headings=scope?.querySelectorAll('h1')||[];
 const scoped=headings.length===1&&!form&&!e.closest('aside,article,li,[role=listitem],[class*=related i],[class*=recommend i]');
 return {scoped,heading:scoped?headings[0].innerText:'',job:job?.jobId||job?.requisitionId||e.getAttribute('aria-controls')||'',labels:meta,href,dialog:!!e.closest('dialog,[role=dialog]'),id:e.getAttribute('data-automation-id')||e.id||''}
}
