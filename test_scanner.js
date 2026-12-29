// Run from the release folder with node test_scanner.js. This is a DOM stub, not a browser.
const fs=require('fs'),assert=require('node:assert/strict');
const source=fs.readFileSync('browser/upload_and_cookies.js','utf8');
const scan=eval('('+source+')');
global.crypto ||= require('node:crypto').webcrypto;
global.location={href:'https://jobs.example.org/job',origin:'https://jobs.example.org'};
global.getComputedStyle=()=>({visibility:'visible',position:'static'});
let node;
global.document={body:{innerText:''},querySelectorAll:s=>s.startsWith('button,')?[node]:[]};
function act(label,near='',file=false,opts={}){
 const parent={innerText:near,id:'',getAttribute:()=>'',querySelectorAll:()=>file?[node]:[],querySelector:s=>s==='input[type=file]'&&file?node:null,matches:()=>false};
 node={innerText:label,labels:[{innerText:label}],files:[],getAttribute:k=>opts[k]||'',setAttribute(){},getClientRects:()=>[1],closest:()=>null,
 matches:s=>s==='input[type=file]'&&file,parentElement:parent,...opts};
 return scan().items.filter(x=>x.safe).map(x=>x.kind).join();
}
let errors=0,total=0;
test('','Accept all','We use cookiesAccept allterms and conditions');
// A browser can concatenate inline button text directly with the preceding text node.
test('cookie','Accept all','We use cookiesAccept all');
test('cookie','Allow all','We use cookiesAllow all');
test('cookie','I agree','Use of cookiesI agree');
test('','Accept all','Candidate agreementAccept all');
test('','Accept all','We use cookies and require agreement to termsAccept all');
test('','Reject all','We use cookiesReject all');
test('','Accept all','We use cookiesettingsAccept all');
function test(want,...args){
 const got=act(...args);total++;
 try{assert.equal(got,want)}catch(e){errors++;console.error(args[0],args[1],JSON.stringify(got),'expected',JSON.stringify(want))}
}
test('cookie','Accept all','We use cookies. Accept all');
test('cookie','Allow all cookies');
test('','Accept all','Terms of service. We use cookies.');
test('','Accept','Accept contract. Cookie policy');
test('','Reject all','We use cookies');
test('','Accept all','We use cookies and would like you to accept our candidate agreement');
test('file','Résumé','',true);
test('file','CV','',true);
test('file','','Upload your resume',true);
test('file','','',true,{'aria-label':'Upload CV'});
test('','Cover letter','Resume and cover letter',true);
test('','Transcript','Resume',true);
test('','Upload file','Resume application',true);
test('','Resume','',true,{form:{action:'https://evil.example.org/send'}});
test('autofill','Autofill with Resume');
test('picker','Choose file','Upload résumé');
test('','Upload from LinkedIn','Resume');
test('','Submit application','Upload résumé');
test('','Upload','Cover letter');
test('','Resume','Join our talent community. Upload your resume',true);
test('','Upload file','Attach your CV or a writing sample',true);
test('','Upload resume','',false,{form:{action:location.href},type:'submit'});
test('','Choose CV','',false,{'aria-label':'Upload a government ID'});
test('','I agree','We use cookies. I agree to the employment terms.');
test('','Upload','Add your resume or supporting documents',true);
test('','Upload','Resume application. Upload your photo',true);
test('','Upload file','If you do not have a resume, upload a personal statement',true);
test('','Accept all','We use cookies. Refuse all or accept all',false,{'aria-label':'Reject all'});
console.log(total,'scanner scenarios,',errors,'failures');process.exitCode=!!errors?1:0;
const open83=eval('('+fs.readFileSync('browser/employer_actions.js','utf8')+')')
const mock83=(label,props={})=>({innerText:label,getAttribute:()=>null,closest:()=>null,...props})
for (const bad of ['Submit application','Easy Apply','Quick Apply','Apply with LinkedIn','One-click apply','Already applied','Withdraw'])assert.equal(open83(mock83(bad)),null)
for (const good of ['Apply','Apply now','Apply manually'])assert.ok(open83(mock83(good)))
assert.equal(open83(mock83('Apply',{form:{querySelector:()=>true}})),null)
assert.equal(open83(mock83('Apply',{type:'submit',form:{method:'POST',querySelector:()=>false}})),null)
assert.ok(open83(mock83('Apply',{closest:s=>s==='a[href]'?{href:'https://company.org/apply'}:null})))
console.log('13 employer control cases passed')
const visibleNode=innerText=>({innerText,getClientRects:()=>[1],closest:()=>null});
const panel=visibleNode('My Information');
let field=visibleNode('');
field.labels=[visibleNode('First Name')];
field.getAttribute=()=>null;
panel.querySelectorAll=s=>s.startsWith('input:not')?[field]:[];
document.querySelectorAll=s=>s.startsWith('main,')?[panel]:[];
assert.equal(scan().personalForm,true);
panel.innerText='Job alerts';
assert.equal(scan().personalForm,false);
panel.innerText='Personal information';
field.labels=[visibleNode('Search')];
assert.equal(scan().personalForm,false);
console.log('3 personal information cases passed');
const workdayForm=eval('('+fs.readFileSync('browser/workday_form.js','utf8')+')');
panel.innerText='My Information';
panel.querySelectorAll=()=>[field];
field.labels=[visibleNode('First Name')];
document.querySelectorAll=s=>s.startsWith('main,')?[panel]:[];
assert.equal(workdayForm(),true);
field.closest=s=>s.includes('aria-busy')?panel:null;
assert.equal(workdayForm(),false);
field.closest=()=>null;
document.querySelectorAll=s=>s.startsWith('main,')?[panel]:[visibleNode('Password')];
assert.equal(workdayForm(),false);
document.querySelectorAll=s=>s.startsWith('main,')?[panel]:[];
panel.innerText='My Information\nSign in to apply';
assert.equal(workdayForm(),false);
console.log('4 Workday handoff cases passed');
