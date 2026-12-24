const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),root=path.resolve(__dirname,'../..'),S=require('../../analyzer/shared-data.js'),M=require('../../analyzer/model.js'),C=require('../../analyzer/chronicle.js');
const d=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(root+'/'+n,'utf8'))),icons=vm.runInNewContext(fs.readFileSync(root+'/analyzer/icons.js','utf8')+';ORCIcons;');
const specs=[[42017,52783,10286,41902],[42018,52784,13467,41901],[42019,52785,7069,41900],[42020,52786,8838,41903],[42021,52787,12808,41904]];
const context={catalog:d.items,recipes:d.recipes,manual:{},scan:{realm:'Prices from another server',prices:{42016:{copper:20000},10286:{copper:1000},13467:{copper:2000},7069:{copper:3000},8838:{copper:4000},12808:{copper:5000}}},raid:{realm:'Ravencraft'}};
for(const [item,spell,material,quest]of specs){
 assert.equal(d.items[item].bop,true);assert.equal(d.items[item].auction,false);assert(!d.items[item].free);assert.equal(d.items[item].useSpell,spell);assert.equal(d.recipes[item].yield,1);assert.deepEqual(d.recipes[item].ingredients.map(p=>[p.item,p.quantity]),[[42016,1],[material,1]]);assert(d.recipes[item].label.includes(String(quest)));assert(icons.textures[icons.items[item]]);
 const expected=(20000+context.scan.prices[material].copper)/10000;
 assert.equal(M.quote(item,context).value,expected);
 assert.equal(M.quote(item,{...context,scan:{...context.scan,prices:{...context.scan.prices,[item]:{copper:1}}}}).value,expected,'BoP must ignore stale finished-item AH prices');
 assert.equal(M.quote(item,{...context,scan:{prices:{[material]:{copper:1000}}}}).value,null,'missing sap must not become zero');
 assert.equal(M.quote(item,{...context,manual:{[item]:3}}).value,3);
 const event={player:'p',consume:'one',evidence:'cast',encounter:'',item:0,candidates:[],kind:2,confidence:2,spell_id:spell,spell:'Sapta effect',consumed:1000,observed:1000};
 let raid=C.summarize({players:{p:{name:'Test'}}},[event],d.items,d.itemNames);assert.equal(raid.ledger[0].item,item);assert(raid.ledger[0].eligible);assert(!M.needsReview(raid.ledger[0]));
 assert.equal(M.calculate(raid,context,{includeEstimates:true}).estimated,expected);
 raid=C.summarize({players:{p:{name:'Test'}}},[{...event,kind:7,consumed:0}],d.items,d.itemNames);
 assert.equal(M.calculate(raid,context,{includeEstimates:true}).costs.length,0);
 assert.equal(M.calculate(raid,context,{includeEstimates:true,includeActive:true}).estimated,expected);
}
for(const material of [42016,12808]){assert(d.items[material].ingredient);assert.notEqual(d.items[material].auction,false);assert(!d.items[material].bop);assert(icons.textures[icons.items[material]]);}
console.log('Five Saptas: exact spells, BoP exclusions, one-unit quest exchanges, complete-material prices, manual overrides, active estimates and artwork passed');
