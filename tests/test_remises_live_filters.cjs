const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const source=fs.readFileSync('server.py','utf8');
const anchor=source.indexOf('def remises_page(pid):');
const next=source.indexOf('def credit_history_page(',anchor);
const section=source.slice(anchor,next);
const match=section.match(/script="""(<script>[\s\S]*?<\/script>)"""\.replace\('__PCT__',str\(remise_pct\)\)/);
assert.ok(match,'Cannot extract actual Remises Review JS');
const script=match[1].replace('<script>','').replace('</script>','').replace('__PCT__','0.8');
function element(id){
  return {id,value:'',textContent:'',style:{display:''},events:{},focus(){},addEventListener(event,cb){this.events[event]=cb;}};
}
const elements=new Map();
for(const id of ['remises-search','remises-buyer','remises-product','remises-status','remises-clear',
 'remises-visible-count','remises-empty','remises-pending-mad','remises-projected-mad','remises-currency-totals',
 'remises-bulk-form','remises-selected-ids','remises-selected-count','remises-select-all','remises-unselect'])
 elements.set(id,element(id));
function order(country,currency,local,mad,buyer,product,status,tracking){
 const checkbox=element('check-'+tracking);checkbox.checked=false;checkbox.value=tracking;
 return {dataset:{market:country,currency,localGap:String(local),madGap:String(mad),
   buyer,product,status,search:tracking+' '+buyer+' '+product},style:{display:''},
   querySelector(q){assert.equal(q,'.remise-select');return checkbox;}};
}
const orders=[
 order('GABON','XAF',1000,15,'A Buyer','Speaker','PENDING','A-1'),
 order('GABON','XAF',500,7.5,'A Buyer','Headphones','APPROVED','A-2'),
 order('MAROC','MAD',20,20,'B Buyer','Speaker','REJECTED','B-1'),
 order('MAROC','MAD',10,10,'B Buyer','Headphones','APPROVED','B-2'),
];
function country(name){
 const cells=new Map();
 for(const key of ['data-count','data-local','data-pending','data-projected','data-approved','data-deduction'])
   cells.set(key,{textContent:''});
 return {dataset:{countryTotals:name},style:{display:''},
  querySelector(selector){const x=cells.get(selector.slice(1,-1));assert.ok(x,selector);return x;}};
}
const countries=[country('GABON'),country('MAROC')];
const bulkButtons=['APPROVED','REJECTED','PENDING'].map(v=>Object.assign(element('button-'+v),{value:v,disabled:true}));
const document={
 getElementById(id){const el=elements.get(id);assert.ok(el,'missing element '+id);return el;},
 querySelectorAll(q){if(q==='[data-remise-row]')return orders;if(q==='[data-country-totals]')return countries;
   if(q==='[data-remise-bulk]')return bulkButtons;throw Error(q);}
};
vm.runInNewContext(script,{document,Map,Array,Number,String,confirm:()=>true}, {timeout:2500});
const byId=id=>elements.get(id);
const actual=id=>byId(id).textContent;
const value=(id,v,event)=>{byId(id).value=v; assert.ok(byId(id).events[event],id+' lacks '+event+' handler');byId(id).events[event]();};
assert.equal(actual('remises-pending-mad'),'15.00');
assert.equal(actual('remises-projected-mad'),'12.00');
assert.equal(actual('remises-visible-count'),'4 / 4 orders');
assert.match(actual('remises-currency-totals'),/1,000.00 XAF/);
assert.doesNotMatch(actual('remises-currency-totals'),/MAD/);
assert.equal(countries[0].querySelector('[data-pending]').textContent,'15.00 MAD');
assert.equal(countries[0].querySelector('[data-projected]').textContent,'12.00 MAD');
assert.equal(countries[0].querySelector('[data-local]').textContent,'1,000.00');
assert.equal(countries[1].querySelector('[data-local]').textContent,'0.00');
value('remises-buyer','A Buyer','change');
assert.equal(actual('remises-visible-count'),'2 / 4 orders');
assert.equal(actual('remises-pending-mad'),'15.00');
assert.equal(actual('remises-projected-mad'),'12.00');
assert.equal(countries[1].style.display,'none');
value('remises-product','Headphones','change');
assert.equal(actual('remises-pending-mad'),'0.00');
assert.equal(actual('remises-projected-mad'),'0.00');
value('remises-status','PENDING','change');
assert.equal(actual('remises-visible-count'),'0 / 4 orders');
assert.equal(actual('remises-pending-mad'),'0.00');
assert.equal(actual('remises-projected-mad'),'0.00');
assert.equal(byId('remises-empty').style.display,'');
value('remises-status','','change');
value('remises-product','','change');
value('remises-search','a-1','input');
assert.equal(actual('remises-pending-mad'),'15.00');
assert.equal(actual('remises-projected-mad'),'12.00');
byId('remises-clear').events.click();
assert.equal(actual('remises-visible-count'),'4 / 4 orders');
assert.equal(actual('remises-pending-mad'),'15.00');
assert.equal(actual('remises-projected-mad'),'12.00');
assert.equal(byId('remises-buyer').value,'');
assert.equal(byId('remises-search').value,'');
value('remises-buyer','B Buyer','change');
assert.equal(actual('remises-pending-mad'),'0.00');
assert.equal(actual('remises-projected-mad'),'0.00');
assert.equal(actual('remises-visible-count'),'2 / 4 orders');
assert.equal(countries[0].style.display,'none');
assert.equal(countries[1].querySelector('[data-local]').textContent,'0.00');
const box=i=>orders[i].querySelector('.remise-select');
assert.equal(actual('remises-selected-count'),'0 selected');
assert.ok(bulkButtons.every(b=>b.disabled));
byId('remises-select-all').checked=true;
byId('remises-select-all').events.change();
assert.equal(actual('remises-selected-count'),'2 selected');
assert.equal(byId('remises-selected-ids').value,'B-1,B-2');
assert.ok(bulkButtons.every(b=>!b.disabled));
value('remises-buyer','A Buyer','change');
assert.equal(actual('remises-selected-count'),'2 selected');
assert.equal(byId('remises-select-all').checked,false);
assert.equal(orders[0].style.display,'');
assert.equal(orders[2].style.display,'none');
byId('remises-select-all').checked=true;
byId('remises-select-all').events.change();
assert.equal(actual('remises-selected-count'),'4 selected');
assert.equal(byId('remises-selected-ids').value,'A-1,A-2,B-1,B-2');
byId('remises-unselect').events.click();
assert.equal(actual('remises-selected-count'),'0 selected');
assert.equal(byId('remises-selected-ids').value,'');
assert.ok(bulkButtons.every(b=>b.disabled));
console.log('PASS: pending totals, filters, bulk select only visible, selection counts and clear');
