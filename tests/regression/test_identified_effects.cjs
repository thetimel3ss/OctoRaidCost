const assert=require('node:assert/strict'),fs=require('node:fs'),C=require('../../analyzer/chronicle.js'),M=require('../../analyzer/model.js'),S=require('../../analyzer/shared-data.js');
const instance={players:{p:{name:'Player'}},encounters:[{id:'first',start_time:'2026-11-28T12:54:20.038Z',end_time:'2026-11-28T12:55:00Z'}]},at=Date.parse('2026-11-28T12:54:20.045Z');
const ev=(kind,extra={})=>({player:'p',consume:'initial',evidence:'e'+kind,encounter:'first',item:0,candidates:[47410],name:'',spell:'Buff',spell_id:36928,kind,confidence:2,consumed:kind===7?0:at,observed:at,...extra});
const catalog={47410:{name:'Concoction of the Emerald Mongoose'},14530:{name:'Heavy Runecloth Bandage'}},ctx={catalog,recipes:{},scan:{prices:{47410:{copper:10000},14530:{copper:10000}}}};
let raid=C.summarize(instance,[ev(3),ev(7)],catalog),row=raid.ledger[0];assert(row.identifiedEffect);assert.equal(row.status,'active');assert.equal(row.timestamp,0);assert.equal(row.evidence[0].consumed,at);assert(!M.needsReview(row));
let calc=enabled=>M.calculate(raid,ctx,{includeEstimates:true,includeActive:enabled});assert.equal(calc(false).costs.length,0);assert.equal(calc(true).estimated,1);
raid=C.summarize(instance,[ev(3),ev(7),ev(7,{consume:'repeat',evidence:'repeat',observed:at+60000}),ev(2,{consume:'later',evidence:'later',consumed:at+120000,observed:at+120000})],catalog);
assert.equal(calc(true).estimated,2);assert.equal(calc(true).costs.filter(r=>r.activeEstimate).length,1);assert.equal(calc(false).estimated,1);
assert.equal(M.calculate(raid,ctx,{includeEstimates:true,includeActive:true},{initial:{exclude:true}}).estimated,1);
for(const events of [[ev(3)],[ev(3),ev(7),ev(4)],[ev(3,{candidates:[47410,47412]}),ev(7,{candidates:[47410,47412]})],[ev(3,{candidates:[14530]}),ev(7,{candidates:[14530]})]]){
 const r=C.summarize(instance,events,catalog).ledger[0];assert(!r.identifiedEffect);assert(M.needsReview(r));
}
(async()=>{
 const instancePath=process.env.ORC_CAPY_INSTANCE_FILE,consumePath=process.env.ORC_CAPY_CONSUME_FILE;
 if(!!instancePath!==!!consumePath)throw Error('Set both ORC_CAPY_INSTANCE_FILE and ORC_CAPY_CONSUME_FILE');
 if(instancePath&&consumePath){
  const data=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(n,'utf8'))),events=await C.decode(new Uint8Array(fs.readFileSync(consumePath))),real=C.summarize(JSON.parse(fs.readFileSync(instancePath)),events,data.items,data.itemNames),player='0x00000000006F5D57',ids=[47410,47412,47414];
  const target=real.ledger.filter(r=>r.player===player&&ids.includes(r.item));
  for(const id of ids){const initial=target.find(r=>r.item===id&&r.identifiedEffect);assert(initial);assert.equal(initial.timestamp,0);assert(!M.needsReview(initial));}
  const context={catalog:data.items,recipes:data.recipes,scan:{prices:Object.fromEntries(ids.map(id=>[id,{copper:10000}]))}};
  const on=M.calculate(real,context,{includeEstimates:true,includeActive:true}),off=M.calculate(real,context,{includeEstimates:true,includeActive:false});
  for(const id of ids){assert.equal(on.costs.filter(r=>r.player===player&&r.item===id&&r.activeEstimate).length,id===47414?0:1);assert.equal(off.costs.filter(r=>r.player===player&&r.item===id&&r.activeEstimate).length,0);}
  console.log('Real Capy raid: all three effects accepted; two optional initial estimates, Dreamwater covered by its prior recorded use');
 }
 console.log('Identified-effect rules, unknown use times, repeated pulls, later casts, manual exclusions and bandage/heal/ambiguity guards passed');
})().catch(e=>{console.error(e);process.exitCode=1});
