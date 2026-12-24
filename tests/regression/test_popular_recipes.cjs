const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..'),S=require('../../analyzer/shared-data.js'),M=require('../../analyzer/model.js');
const d=S.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(root+'/'+n,'utf8')));
const expected={13457:[[7068,1],[4625,1],[8925,1]],13461:[[11176,1],[13463,1],[8925,1]],13444:[[13463,2],[13467,2],[8925,1]],20007:[[13463,1],[13466,2],[8925,1]],13442:[[8846,3],[8925,1]],13452:[[13465,2],[13466,2],[8925,1]],61224:[[8925,1],[11176,1],[61198,1]],9206:[[8838,1],[8846,1],[8925,1]],13454:[[13463,3],[13465,1],[8925,1]],3825:[[3355,1],[3821,1],[3372,1]],20749:[[14344,2],[4625,3],[18256,1]],20748:[[14344,2],[8831,3],[18256,1]],8956:[[4625,1],[3821,1],[8925,1]],7676:[[2452,1],[159,1]],14530:[[14047,2]]};
const ctx={catalog:d.items,recipes:d.recipes,scan:{prices:{}},manual:{},policy:'minimum'};
for(const [id,parts]of Object.entries(expected)){
 assert.equal(d.recipes[id].yield,1);assert.deepEqual(d.recipes[id].ingredients.map(p=>[p.item,p.quantity]),parts);
 for(const [material]of parts)if(d.items[material].vendorCopper===undefined)ctx.scan.prices[material]={copper:Number(material)%77+100};
 const calculated=parts.reduce((n,[material,q])=>n+q*(d.items[material].vendorCopper??ctx.scan.prices[material].copper),0)/10000;
 assert(Math.abs(M.quote(id,ctx).value-calculated)<1e-10,'Craft cost '+id);
 ctx.scan.prices[id]={copper:12345};assert.equal(M.quote(id,ctx).value,1.2345,'Finished auction must take precedence '+id);delete ctx.scan.prices[id];
}
assert.equal(d.items[18256].vendorCopper,6000);assert.equal(d.items[159].vendorCopper,5);
for(const id of [18256,159]){assert.equal(d.items[id].vendorBuyCount,5);assert.equal(d.items[id].auction,false);ctx.scan.prices[id]={copper:999999};assert.equal(M.quote(id,ctx).kind,'vendor');}
for(const id of [20748,20749]){assert.equal(d.items[id].charges,5);const row={item:id,name:d.items[id].name,charges:5};assert(Math.abs(M.perUse(row,ctx).value-M.quote(id,ctx).value/5)<1e-10);}
assert(!d.recipes[954]&&!d.recipes[1450],'Scrolls and Potion of Fervor must remain without recipes');
console.log('15 popular recipes: exact ingredients/yields, NPC package unit prices, AH priority, oil charges and scroll/Fervor exclusions passed');
