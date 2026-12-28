ref=>{
 const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';
 const main=document.querySelector('main,[role=main]')||document.body;
 const nodes=sel=>[...main.querySelectorAll(sel)].filter(e=>visible(e)&&!e.closest('aside,nav,[role=dialog],.jobs-similar-jobs-list,.jobs-search-results-list,[data-occludable-job-id]'));
 const txt=e=>(e?.innerText||'').trim();
 const links=nodes('a[href*="/jobs/view/"]').filter(a=>new URL(a.href).pathname.match(/\/jobs\/view\/(?:[^/]*-)?(\d+)/)?.[1]===ref);
 const titles=[...links,...nodes('h1,h2,h3,[role=heading],[data-testid*="job-title"],.job-details-jobs-unified-top-card__job-title,.jobs-unified-top-card__job-title')].map(txt).filter(x=>x&&x.length<300);
 const company=nodes('.job-details-jobs-unified-top-card__company-name,.jobs-unified-top-card__company-name,[data-testid="company-name"],a[href*="/company/"]').map(txt).find(x=>x&&x.length<150)||'';
 const body=nodes('#job-details,[data-testid="job-details"],.jobs-description,.jobs-description-content__text,[class*="jobs-description__content"],[data-testid*="job-description"]').map(txt).sort((a,b)=>b.length-a.length)[0]||'';
 const text=txt(main);
 return {titles,company,body:body.slice(0,12000),text:text.slice(0,18000),tab:document.title};
}
