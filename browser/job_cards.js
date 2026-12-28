() => {

 const out={}, visible=e=>e.getClientRects().length && e.getBoundingClientRect().width>0;
 for (const e of document.querySelectorAll('a[href*="/jobs/view/"],a[href*="currentJobId="],[data-job-id],[data-occludable-job-id],[data-job-posting-id],[data-entity-urn*="jobPosting"],[data-urn*="jobPosting"],li,[role=listitem],[role=button],article')){
 if (!visible(e)) continue;
 const t=(e.innerText||'').trim();
 if(!t || t.length>1000 || !/\b(intern(ship)?s?|summer (analyst|associate)|co-op)\b/i.test(t)) continue;
 const joblink='a[href*="/jobs/view/"],a[href*="currentJobId="],a[href*="jobId="]';
 const a=e.closest(joblink)||e.querySelector(joblink);
 const u=new URL(a?.href||location.origin);
 if(!/(^|\.)linkedin\.com$/.test(u.hostname))continue;
 const box=e.closest('[data-job-id],[data-job-posting-id],[data-occludable-job-id],[data-entity-urn*="jobPosting"],[data-urn*="jobPosting"]')||e;
 const data=box.dataset;
 const nested=[...e.querySelectorAll('[data-job-id],[data-job-posting-id],[data-occludable-job-id],[data-entity-urn],[data-urn]')].map(x=>x.dataset);
 const subids=new Set(nested.flatMap(d=>[d.jobId,d.jobPostingId,d.occludableJobId,(d.entityUrn||d.urn||'').match(/jobPosting:(\d+)/i)?.[1]]).filter(v=>/^\d+$/.test(v)));
 const nestedId=subids.size===1?[...subids][0]:null;
 const urn=[data.entityUrn,data.urn,data.jobId].join(' ').match(/(?:jobPosting|fsd_jobPosting|job):([0-9]+)/i);
 const id=u.pathname.match(/\/jobs\/view\/(?:[^/]*-)?(\d+)/)?.[1]||data.jobPostingId||data.occludableJobId||urn?.[1]||(/^\d+$/.test(data.jobId)?data.jobId:null)||nestedId||u.searchParams.get('currentJobId')||u.searchParams.get('jobId');
 if(id && /^\d+$/.test(id)) out[id]=t.split('\n').find(x=>/intern|summer (analyst|associate)|co-op/i.test(x))||t.split('\n')[0];
 else if(e.getBoundingClientRect().left<innerWidth*.48 && t.length<500 && !e.querySelector('li') && t.includes('\n')){
 let target=[...e.querySelectorAll('a,[role=link],strong')].find(x=>/intern|summer (analyst|associate)|co-op/i.test(x.innerText||''))||e;
 if(target.closest('button,[role=button]') && /^(?:easy )?apply/i.test(target.innerText.trim()))continue;
 if(!target.dataset.recruitCard)target.dataset.recruitCard=crypto.randomUUID();
 out['card'+target.dataset.recruitCard]=t.split('\n').find(x=>/intern|summer (analyst|associate)|co-op/i.test(x))||t.split('\n')[0];
 }
 }return out}
