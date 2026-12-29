()=>{
        const visible=e=>e.getClientRects().length && getComputedStyle(e).visibility!=='hidden' &&
            !e.closest('[inert],[aria-hidden=true]');
        const any=sel=>[...document.querySelectorAll(sel)].some(visible);
        if(any('input[type=password],input[autocomplete=one-time-code],iframe[src*="captcha"],[aria-modal=true]:not([data-automation-id="applicationForm"])'))return false;
        return [...document.querySelectorAll('main,form,[role=main],[role=form],[data-automation-id=jobApplicationPage],[data-automation-id=applicationForm]')].some(panel=>{
            if(!visible(panel)||!/\b(my information|personal information|my experience|application questions|autofill with r[eé]sum[eé]|voluntary disclosures|review application|application for|upload (?:a )?r[eé]sum[eé])\b/i.test(panel.innerText))return false;
            if(/sign in to apply|verify your email|verification code|one.time (code|passcode|password)|verify (that )?you are (a )?human/i.test(panel.innerText))return false;
            return [...panel.querySelectorAll('input,textarea,select,button,[role=combobox]')].some(e=>{
                if(!visible(e)||e.disabled||e.closest('header,nav,[aria-busy=true],[aria-disabled=true]'))return false;
                const label=[e.innerText,e.getAttribute('aria-label'),e.getAttribute('data-automation-id'),...Array.from(e.labels||[],l=>l.innerText)].join(' ');
                return /first name|last name|given name|family name|phone number|legalName|formField-|country|upload (?:a )?r[eé]sum[eé]|select files?|attach (?:a )?r[eé]sum[eé]|drop files? here|save and continue|submit application/i.test(label) ||
                    (e.type==='file' && /r[eé]sum[eé]/i.test(panel.innerText));
            });
        });
    }
