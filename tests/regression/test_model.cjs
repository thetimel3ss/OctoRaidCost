const assert=require('node:assert/strict'),ORC=require('../../analyzer/model.js');
const raid={realm:'N',start:1000,players:{p:{name:'Player',class:'MAGE'}},encounters:[{id:'boss',boss:true,outcome:'clean'},{id:'trash',boss:false,outcome:'clean'},{id:'wipe',boss:true,outcome:'reset'}],ledger:[
 {id:'one',player:'p',item:1,name:'Potion',quantity:1,charges:1,status:'observed',timestamp:1000,encounter:'boss'},
 {id:'two',player:'p',item:1,name:'Potion',quantity:1,charges:1,status:'observed',timestamp:61000,encounter:'wipe'},
 {id:'three',player:'p',item:1,name:'Potion',quantity:1,charges:1,status:'inferred',eligible:true,timestamp:121000,encounter:'trash'},
 {id:'aura',player:'p',item:1,name:'Potion',quantity:1,status:'inferred',eligible:false},
 {id:'active',player:'p',item:1,name:'Potion',quantity:1,status:'active'}]};
const ctx={raid,scan:{realm:'N',prices:{1:{copper:20000,medianCopper:30000,historicalCopper:40000}}},manual:{},catalog:{1:{name:'Potion'}},recipes:{2:{yield:2,ingredients:[{item:1,quantity:3}]}}};
let r=ORC.calculate(raid,ctx);
assert.equal(r.observed,4);assert.equal(r.estimated,2);assert.equal(r.totals[0].total,4);
assert.equal(ORC.calculate(raid,ctx,{includeEstimates:true}).totals[0].total,6);
assert.equal(ORC.calculate(raid,ctx,{segment:'kills'}).observed,2);
assert.equal(ORC.calculate(raid,ctx,{segment:'wipes'}).observed,2);
assert.equal(ORC.calculate(raid,ctx,{segment:'trash'}).estimated,2);
assert.equal(ORC.calculate(raid,ctx,{start:0,end:0.5}).observed,2);
assert.equal(ORC.calculate(raid,ctx,{encounter:'boss'}).observed,2);
assert.equal(ORC.quote(2,ctx).value,3);
assert.equal(ORC.quote(2,{...ctx,scan:{realm:'N',prices:{}}}).value,null);
assert.equal(ORC.quote(1,{...ctx,policy:'median'}).value,3);
assert.equal(ORC.quote(1,{...ctx,policy:'historical'}).value,4);
assert.equal(ORC.quote(1,{...ctx,manual:{1:0}}).value,0);
assert.equal(ORC.quote(1,{...ctx,scan:{realm:'Other',prices:{1:{copper:1}}}}).value,0.0001);
assert.equal(ORC.quote(3,{...ctx,recipes:{3:{yield:1,ingredients:[{item:3,quantity:1}]}}}).value,null);
assert.equal(ORC.perUse({item:1,name:'Oil',charges:5},ctx).value,0.4);
r=ORC.calculate(raid,ctx,{}, {active:{item:1,quantity:2}});
assert.equal(r.estimated,6);assert.equal(r.observed,4);
assert.equal(ORC.calculate(raid,ctx,{}, {one:{exclude:true}}).observed,2);
assert.equal(ORC.perUse({item:1,name:'Oil',charges:5},{...ctx,charges:{1:2}}).value,1);
console.log('Pricing, filters, estimates, recipes and manual review passed');
const utilityRaid={realm:'N',players:{p:{name:'Player'},q:{name:'Other'}},ledger:[
 {id:'soul',player:'p',item:16896,name:'Major Soulstone',status:'observed',quantity:2},
 {id:'poison',player:'p',item:8928,name:'Instant Poison VI',status:'observed',quantity:3},
 {id:'innervate',player:'p',item:99,name:'Innervate',status:'observed',quantity:1},
 {id:'toy',player:'p',item:100,name:'Add Toy to Collection',status:'observed',quantity:1},
 {id:'pot',player:'p',item:1,name:'Potion',status:'observed',quantity:2},
 {id:'other',player:'q',item:101,name:'Elixir of Poison Resistance',status:'observed',quantity:1}
]};
const utilityContext={...ctx,raid:utilityRaid,manual:{16896:500,8928:20}};
const utilityResult=ORC.calculate(utilityRaid,utilityContext);
assert.equal(utilityResult.observed,64);
assert.equal(utilityResult.usage.length,3);
assert.equal(utilityResult.costs.length,3);
assert.equal(ORC.playerItems(utilityResult.costs,'p',utilityContext).length,2);
assert.equal(ORC.playerItems(utilityResult.usage,'p',utilityContext).find(r=>r.item===16896).quantity,2);
assert.equal(ORC.trackingPolicy({name:'Elixir of Poison Resistance'}).only,false);
assert.equal(ORC.trackingPolicy({name:'Potion',evidence:[{spell:'Add Toy to Collection'}]}).only,true);
console.log('Usage-only classification and sparse per-player breakdown passed');
assert.deepEqual(ORC.pricePolicies({prices:{1:{copper:20000,medianCopper:30000}}}),['minimum','median']);
assert.deepEqual(ORC.pricePolicies({prices:{1:{historicalCopper:20000}}}),['historical']);
assert.deepEqual(ORC.pricePolicies({prices:{1:{copper:-1}}}),[]);
console.log('Available price policies do not advertise absent historical values');
const acceptedEffect={item:20007,name:'Mageblood Potion',status:'inferred',eligible:true};
const unresolvedEffect={...acceptedEffect,eligible:false};
assert.equal(ORC.needsReview(acceptedEffect),false);
assert.equal(ORC.needsReview(unresolvedEffect),true);
assert.equal(ORC.needsReview({name:'Potion',status:'ambiguous'}),true);
assert.equal(ORC.needsReview({name:'Potion',status:'active'}),true);
assert.equal(ORC.needsReview({name:'Potion',status:'reviewed'}),false);
assert.equal(ORC.needsReview({name:'Potion',status:'observed'}),false);
assert.equal(ORC.needsReview({name:'Food',status:'recovery'}),false);
assert.equal(ORC.needsReview({name:'Potion',status:'excluded'}),false);
assert.equal(ORC.needsReview({name:'Major Soulstone',status:'inferred',eligible:false}),false);
assert.equal(ORC.matchesEvidence(acceptedEffect,'actionable'),false);
assert.equal(ORC.matchesEvidence(acceptedEffect,'inferred'),true);
assert.equal(ORC.matchesEvidence(acceptedEffect,'all'),true);
console.log('Needs review excludes accepted estimates and completed decisions without hiding their evidence');
const unpricedRaid={realm:'N',players:{p:{name:'Player'}},ledger:[
 {id:'known',player:'p',item:1,name:'Known potion',status:'observed',quantity:2},
 {id:'effect',player:'p',item:2,name:'Identified elixir',status:'inferred',eligible:true,quantity:3},
 {id:'uncertain',player:'p',item:0,name:'Shared effect',status:'ambiguous',quantity:1,candidates:[1,2]}
]};
const unpricedContext={raid:unpricedRaid,scan:{realm:'N',prices:{}},manual:{},catalog:{},recipes:{}};
const unpriced=ORC.calculate(unpricedRaid,unpricedContext,{includeEstimates:true});
assert.equal(unpriced.missing,5);assert.equal(unpriced.costs.length,2);
assert.equal(ORC.unpricedItems(unpriced,unpricedContext).length,2);
assert.equal(ORC.playerItems(unpriced.costs,'p',unpricedContext).reduce((sum,r)=>sum+r.quantity,0),5);
assert.deepEqual(unpriced.rows.filter(ORC.needsReview).map(r=>r.id),['uncertain']);
const filledContext={...unpricedContext,manual:{1:2,2:1}};
const filled=ORC.calculate(unpricedRaid,filledContext,{includeEstimates:true});
assert.equal(filled.observed,4);assert.equal(filled.estimated,3);assert.equal(filled.missing,0);
assert.equal(ORC.unpricedItems(filled,filledContext).length,0);
assert.deepEqual(filled.rows.filter(ORC.needsReview).map(r=>r.id),['uncertain']);
console.log('Missing prices preserve identified quantities and stay separate from ambiguous-use decisions');

// Fixed NPC quotations override stale AH records; manual quotes remain authoritative.
const npcContext={...ctx,catalog:{1:{name:'Vendor item',vendorCopper:700,auction:false},2:{name:'Demonic Rune',fixedCopper:0,fixedPriceLabel:'Mob drop (0g assumption)',auction:false}}};
assert.equal(ORC.quote(1,npcContext).value,0.07);
assert.match(ORC.quote(1,npcContext).source,/NPC vendor/);
assert.equal(ORC.quote(1,{...npcContext,scan:{realm:'Other',prices:{}}}).value,0.07);
assert.equal(ORC.quote(1,{...npcContext,manual:{1:0.05}}).value,0.05);
assert.equal(ORC.quote(2,npcContext).value,0);
assert.equal(ORC.quote(2,{...npcContext,manual:{2:3}}).value,3);
assert.equal(ORC.trackingPolicy({item:2,name:'Demonic Rune'}).only,false);
const runeRaid={realm:'N',players:{p:{name:'Player'}},ledger:[{id:'rune',player:'p',item:2,name:'Demonic Rune',status:'observed',quantity:3}]};
const runeResult=ORC.calculate(runeRaid,{...npcContext,raid:runeRaid},{},{});
assert.equal(runeResult.costs[0].quantity,3);
assert.equal(runeResult.missing,0);
console.log('NPC unit pricing, manual overrides and zero-valued rune quantities passed');

// Quest tea is zero-valued; herbal tea uses shards, with no price transfer between IDs.
const teaContext={...ctx,scan:{realm:'N',prices:{61198:{copper:100000}}},catalog:{15723:{name:'Tea with Sugar',fixedCopper:0,fixedPriceLabel:'Quest reward (0g valuation)'},61675:{name:'Nordanaar Herbal Tea'}},recipes:{61675:{yield:5,ingredients:[{item:61198,quantity:1}]}}};
assert.equal(ORC.quote(15723,teaContext).value,0);
assert.equal(ORC.quote(61675,teaContext).value,2);
assert.equal(ORC.quote(61675,{...teaContext,scan:{realm:'N',prices:{}}}).value,null);
assert.equal(ORC.quote(15723,{...teaContext,manual:{15723:1}}).value,1);
console.log('Quest tea and shard-derived herbal tea stay separate');

// Alternatives are complete routes, never independently selected coins or pooled costs.
const altRecipes={100:{name:'Honor Token',routes:[
 {label:'Set A',yield:1,ingredients:[{item:11,quantity:1},{item:12,quantity:1},{item:13,quantity:1}]},
 {label:'Set B',yield:1,ingredients:[{item:21,quantity:1},{item:22,quantity:1},{item:23,quantity:1}]},
 {label:'Red bijou',yield:1,ingredients:[{item:31,quantity:1}]}
]},200:{name:'Zanza',yield:1,ingredients:[{item:100,quantity:1}]}};
const altCtx={raid:{realm:'N'},scan:{realm:'N',prices:{}},manual:{11:1,12:2,13:3,21:0.1,22:0.1,31:8},catalog:{},recipes:altRecipes};
let alt=ORC.quote(200,altCtx);assert.equal(alt.value,6);assert.match(alt.source,/Set A/);
alt=ORC.quote(200,{...altCtx,manual:{...altCtx.manual,23:0.1}});assert.ok(Math.abs(alt.value-0.3)<1e-10);assert.match(alt.source,/Set B/);
alt=ORC.quote(200,{...altCtx,manual:{...altCtx.manual,31:2}});assert.equal(alt.value,2);assert.match(alt.source,/Red bijou/);
assert.equal(ORC.quote(200,{...altCtx,manual:{11:0.1,22:0.1,13:0.1}}).value,null);
assert.equal(ORC.quote(200,{...altCtx,manual:{}}).value,null);
assert.equal(ORC.quote(200,{...altCtx,manual:{31:0}}).value,0);
assert.equal(ORC.quote(200,{...altCtx,manual:{...altCtx.manual,100:4}}).value,4);
assert.equal(ORC.quote(200,{...altCtx,manual:{...altCtx.manual,200:9}}).value,9);
assert.equal(ORC.quote(200,{...altCtx,ingredients:false}).value,null);
assert.equal(ORC.quote(200,{...altCtx,manual:{},scan:{realm:'Other',prices:{31:{copper:1}}}}).value,0.0001);
assert.equal(ORC.quote(200,{...altCtx,manual:{},scan:{realm:'N',prices:{31:{copper:10000,medianCopper:20000,historicalCopper:30000}}},policy:'median'}).value,2);
assert.equal(ORC.quote(200,{...altCtx,manual:{},scan:{realm:'N',prices:{31:{copper:10000,medianCopper:20000,historicalCopper:30000}}},policy:'historical'}).value,3);
const cycleCtx={...altCtx,manual:{31:4},recipes:{...altRecipes,100:{routes:[{label:'Cycle',yield:1,ingredients:[{item:200,quantity:1}]},{label:'Valid',yield:1,ingredients:[{item:31,quantity:1}]}]}}};
assert.equal(ORC.quote(200,cycleCtx).value,4);
const originalRecipes=JSON.stringify(altRecipes);ORC.quote(200,altCtx);assert.equal(JSON.stringify(altRecipes),originalRecipes);
console.log('Alternative token routes, missing inputs, nested source labels, cycles and overrides passed');

// Non-auctionable quest outputs must not reuse old AH/Aux quotations.
const questCtx={...ctx,catalog:{1:{name:'Quest output',auction:false},2:{name:'Material'}},recipes:{1:{yield:3,ingredients:[{item:2,quantity:3}]}},scan:{realm:'N',prices:{1:{copper:990000,historicalCopper:990000},2:{copper:20000,historicalCopper:30000}}},manual:{}};
assert.equal(ORC.quote(1,questCtx).value,2);
assert.equal(ORC.quote(1,{...questCtx,policy:'historical'}).value,3);
assert.equal(ORC.quote(1,{...questCtx,scan:{realm:'N',prices:{1:{copper:990000}}}}).value,null);
assert.equal(ORC.quote(1,{...questCtx,manual:{1:7}}).value,7);
assert.equal(ORC.quote(1,{...questCtx,scan:{realm:'Other',prices:questCtx.scan.prices}}).value,2);
console.log('Quest outputs ignore stale market prices and retain recipe/manual valuation');
// Identity coverage is independent of price availability and manual valuation.
const catalogGap={costs:[{item:1,name:'Known',quantity:2},{item:9,name:'Custom',quantity:3},{item:9,name:'Custom',quantity:1},{item:0,name:'Unknown identity',quantity:1}]};
assert.deepEqual(ORC.uncataloguedItems(catalogGap,{catalog:{1:{}},manual:{9:3}}),[{item:9,name:'Custom',quantity:4}]);
const agedCtx={...ctx,manual:{},scan:{realm:'N',startedAt:1000,prices:{1:{copper:10000},3:{copper:20000,scannedAt:2000}}},recipes:{2:{yield:2,ingredients:[{item:1,quantity:3},{item:3,quantity:1}]}}};
const agedQuote=ORC.quote(2,agedCtx);
assert.equal(agedQuote.value,2.5);assert.equal(agedQuote.kind,'recipe');assert.equal(agedQuote.date,1000);assert.equal(agedQuote.yield,2);
assert.equal(agedQuote.parts[0].quantity,3);assert.equal(agedQuote.parts[0].quote.value,1);
assert.equal(ORC.priceAge(agedQuote,(1000+9*86400)*1000),9);
assert.equal(ORC.priceAge(ORC.quote(2,{...agedCtx,manual:{2:4}})),null);
assert.equal(ORC.priceAge({date:2000},1000*1000),0);
assert.equal(ORC.priceAge({date:null}),null);
console.log('Catalog coverage and dated ingredient calculation details passed');

// Simple Slingshot is consumed: repeated direct/effect-derived uses incur unit prices.
const slingCatalog={42229:{name:'Simple Slingshot',charges:1}};
const slingRaid={realm:'N',players:{p:{name:'Player'}},ledger:[
 {id:'sling1',player:'p',item:42229,name:'Simple Slingshot',quantity:1,charges:1,status:'observed'},
 {id:'sling2',player:'p',item:42229,name:'Simple Slingshot',quantity:1,charges:1,status:'inferred',eligible:true}
]};
const slingContext={catalog:slingCatalog,scan:{realm:'N',prices:{42229:{copper:20000}}},raid:slingRaid};
const slingResult=ORC.calculate(slingRaid,slingContext,{includeEstimates:true});
assert.equal(ORC.trackingPolicy(slingRaid.ledger[0]).only,false);
assert.equal(slingResult.costs.length,2);assert.equal(slingResult.usage.length,0);
assert.equal(slingResult.observed,2);assert.equal(slingResult.estimated,2);
assert.equal(slingResult.totals[0].total,4);
assert.equal(ORC.calculate(slingRaid,{...slingContext,scan:{realm:'N',prices:{}}}).missing,2);
console.log('Simple Slingshot repeated uses incur unit costs and retain unpriced quantities');

const stackContext={...slingContext,scan:{realm:'N',prices:{42229:{copper:200000/200}}}};
const stackRaid={...slingRaid,ledger:[{...slingRaid.ledger[0],quantity:3}]};
assert.equal(ORC.perUse(stackRaid.ledger[0],stackContext).value,0.1);
assert.ok(Math.abs(ORC.calculate(stackRaid,stackContext).totals[0].total-0.3)<1e-10);
console.log('200-unit auction at 20g: 0.1g/unit, three uses cost 0.3g');

// NPC reagent recipes work without scans and ignore stale poison AH prices.
const shared=require('../../analyzer/shared-data.js'),fs=require('node:fs'),path=require('node:path');
const poisonData=shared.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(path.join(__dirname,'../..',n),'utf8')));
const poisonContext={catalog:poisonData.items,recipes:poisonData.recipes,scan:{prices:{8928:{copper:9999999},8924:{copper:9999999}}}};
const craftCopper={6947:24,6949:100,6950:140,8926:700,8927:800,8928:900,2892:140,2893:240,8984:800,8985:1000,20844:1200,54009:1000,54010:1200,3775:54,3776:1100,5237:74,6951:320,9186:1100,10918:190,10920:290,10921:900,10922:1100};
for(const [id,copper]of Object.entries(craftCopper)){
 const item=poisonData.items[id],quote=ORC.quote(id,poisonContext);
 assert.equal(item.auction,false);assert.equal(item.charges,1);assert.equal(ORC.trackingPolicy(item).only,false);
 assert.ok(Math.abs(quote.value*10000-copper)<1e-8,id);assert.equal(quote.kind,'recipe');
}
const poisonRaid={players:{p:{name:'Rogue'}},ledger:[
 {id:'apply',player:'p',item:8928,name:'Instant Poison VI',charges:1,status:'observed',quantity:2},
 {id:'active',player:'p',item:8928,name:'Instant Poison VI',charges:1,status:'active',quantity:1},
 {id:'effect',player:'p',item:8928,name:'Instant Poison VI',charges:1,status:'inferred',eligible:true,quantity:1},
 {id:'ambiguous',player:'p',item:0,name:'Poison',status:'ambiguous',quantity:1}
]};
const poisonResult=ORC.calculate(poisonRaid,poisonContext,{includeEstimates:true});
assert.ok(Math.abs(poisonResult.observed-0.18)<1e-10);assert.ok(Math.abs(poisonResult.estimated-0.09)<1e-10);assert.ok(Math.abs(poisonResult.totals[0].total-0.27)<1e-10);
assert.equal(poisonResult.costs.length,2);assert.equal(poisonResult.usage.length,0);
assert.equal(ORC.quote(8928,{...poisonContext,manual:{8928:0.5}}).value,0.5);
assert.ok(Math.abs(ORC.quote(8928,{...poisonContext,manual:{8924:0.02}}).value-0.13)<1e-10);
assert.equal(ORC.quote(8925,poisonContext).value,0.05);
console.log('All 22 poison recipes: NPC unit pricing, stale AH exclusion, application costs, active/ambiguous filtering and manual overrides passed');

// Audit decisions retain free/quest uses and ignore non-player or permanent actions.
const auditContext={catalog:poisonData.items,recipes:poisonData.recipes,scan:{prices:{}}};
const healthstoneIds=[5509,5510,5511,5512,9421,19004,19005,19006,19007,19008,19009,19010,19011,19012,19013];
for(const id of [...healthstoneIds,8007,51934]){
 assert.equal(auditContext.catalog[id].free,true);assert.equal(auditContext.catalog[id].auction,false);
 assert.equal(ORC.quote(id,auditContext).value,0);
}
assert.equal(ORC.trackingPolicy({name:'Mana Citrine'}).only,true);
assert.equal(ORC.quote(5205,auditContext).value,0);assert.equal(ORC.quote(5205,{...auditContext,manual:{5205:2}}).value,2);
const ignoredIds=[19974,60770,61183,15564,92000,7762];
const auditRaid={players:{p:{name:'Player'}},ledger:[
 ...ignoredIds.map(item=>({id:'ignore'+item,player:'p',item,name:'Unresolved name',quantity:1,status:'inferred',eligible:true,timestamp:1000,evidence:[{kind:2}]})),
 {id:'pet',player:'p',item:0,name:'Unknown pet',effectName:'Add Companion to Collection',evidence:[{kind:2,spell:'Add Companion to Collection'}],quantity:1,status:'ambiguous'},
 {id:'gem',player:'p',item:8007,name:'Mana Citrine',status:'observed',quantity:2},
 {id:'frond',player:'p',item:5205,name:'Sprouted Frond',status:'observed',quantity:3}
]};
const auditResult=ORC.calculate(auditRaid,{...auditContext,manual:Object.fromEntries(ignoredIds.map(id=>[id,999]))},{includeEstimates:true});
assert.equal(auditResult.rows.length,9);assert.equal(auditResult.costs.length,1);assert.equal(auditResult.costs[0].quantity,3);
assert.equal(auditResult.usage.length,1);assert.equal(auditResult.usage[0].quantity,2);assert.equal(auditResult.missing,0);assert.equal(auditResult.observed,0);
assert.ok(auditResult.rows.filter(r=>ignoredIds.includes(r.item)||r.id==='pet').every(r=>!ORC.needsReview(r)));
for(const id of [...ignoredIds,7762,1851])assert.equal(auditContext.catalog[id],undefined);
const berryContext={...auditContext,scan:{prices:{51714:{copper:2000},42005:{copper:100},3713:{copper:300}}}};
assert.ok(Math.abs(ORC.quote(42131,berryContext).value-0.242)<1e-10);
assert.equal(ORC.quote(42131,{...berryContext,scan:{prices:{...berryContext.scan.prices,42131:{copper:1000}}}}).value,0.1);
assert.equal(ORC.quote(42131,auditContext).value,null);
for(const id of [42131,51714,42005])assert.notEqual(auditContext.catalog[id].auction,false);
console.log('Audit catalog decisions: free class items, quest-zero quantities, ignored utility evidence and Aromatic Berries recipe passed');
