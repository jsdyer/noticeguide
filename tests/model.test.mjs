import test from 'node:test';import assert from 'node:assert/strict';import {decodeNotice,EXAMPLE,MAX_INPUT,reportText} from '../web/model.mjs';
test('extracts fictional notice with evidence and does not adjudicate',()=>{const r=decodeNotice(EXAMPLE);assert.equal(r.fields[0].values[0],'Example Rights Company');assert.deepEqual(r.ipv4,['192.0.2.24']);assert(r.flags.some(f=>f.kind.includes('payment')));assert(reportText(r).includes('not legal advice'));});
test('does not call education or negated instruction a payment demand',()=>{assert.equal(decodeNotice('You do not need to pay a settlement. Notices must not contain a payment demand.').flags.length,0);});
test('preserves date timezone and does not mistake forwarding date for event',()=>{const r=decodeNotice('Date: 2026-10-29\nInfringement date: 2026-10-20 13:02 UTC');assert.deepEqual(r.fields[5].values,['2026-10-20 13:02 UTC']);});
test('unlabelled fields remain unknown, no invented claimant',()=>{const r=decodeNotice('Someone says a thing.');assert(r.fields.every(f=>!f.values.length));});
test('court correspondence and personal information request are review flags',()=>{const r=decodeNotice('Please provide your name and address.\nStatement of claim served with court file 123');assert.equal(r.flags.length,2);});
test('XML text remains text, malicious markup is not interpreted',()=>{assert.equal(decodeNotice('<Title>A film</Title>').fields[2].values[0],'A film');assert.equal(decodeNotice('<img src=x onerror=alert(1)>').flags.length,0);});
test('rejects oversized input and invalid IP addresses',()=>{assert.throws(()=>decodeNotice('x'.repeat(MAX_INPUT+1)));assert.equal(decodeNotice('999.999.999.999').ipv4.length,0);});
test('URLs are identified as text and settlement links are flagged',()=>{const r=decodeNotice('https://example.invalid/payment?id=1');assert.equal(r.urls.length,1);assert(r.flags.some(f=>f.kind.includes('hyperlink')));});

test('flag evidence preserves whole URLs and decimal amounts',()=>{const r=decodeNotice('Settlement link: https://example.invalid/pay?case=123. Pay $250.50 to settle this claim. You do not need to provide your name.');const offer=r.flags.find(f=>f.kind==='Possible settlement offer'&&f.evidence.startsWith('Settlement link'));assert.equal(offer.evidence,'Settlement link: https://example.invalid/pay?case=123.');const demand=r.flags.find(f=>f.kind==='Possible payment demand');assert.equal(demand.evidence,'Pay $250.50 to settle this claim.');assert(!r.flags.some(f=>f.kind==='Possible request for personal information'));});

test('forwarded demand stays visible after the ISP warns against payment',()=>{
 const r=decodeNotice(EXAMPLE);
 const link=r.flags.find(f=>f.kind.includes('hyperlink'));
 assert.equal(link.evidence,'https://example.invalid/case/DEMO');
 assert.equal(r.flags.filter(f=>f.kind==='Possible payment demand').length,1);
 assert.ok(r.flags.every(f=>!f.evidence.includes('Do not pay')));
 assert.ok(reportText(r).includes(link.evidence));
});
test('an opaque URL needs a relevant label before the reader can flag it',()=>{
 const url='https://example.invalid/abc123';
 for(const caption of ['Payment portal','Settlement URL','Payment link']){
   const r=decodeNotice(caption+': '+url+'.');
   assert.deepEqual(r.flags.filter(f=>f.kind.includes('hyperlink')).map(f=>f.evidence),[url]);
 }
 for(const caption of ['More details','Do not use the payment link','Notices must not contain a settlement link']){
   const r=decodeNotice(caption+': '+url);
   assert.equal(r.flags.length,0);
   assert.deepEqual(r.urls,[url]);
 }
});
