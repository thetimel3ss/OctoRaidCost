const assert=require('node:assert/strict'),C=require('../../analyzer/chronicle-cache.js');
(async()=>{
 let time=1000000000,calls=0,writes=0;const records=new Map(),store={read:async k=>records.get(k),remove:async k=>records.delete(k),write:async(k,v)=>{writes++;records.set(k,structuredClone(v));}};
 const cache=C.create(store,()=>time),fetcher=async()=>{calls++;return {instance:{id:'raid',revision:calls},compressed:new Uint8Array([1,2,3])};},validate=async p=>{assert(p.compressed instanceof Uint8Array);if(!p.instance.id)throw Error('Corrupt instance');return p.instance.revision;};
 assert.equal(await cache.load('raid',fetcher,validate),1);assert.equal(writes,1);
 let hit=false;assert.equal(await cache.load('raid',fetcher,validate,()=>hit=true),1);assert(hit);assert.equal(calls,1);
 time+=C.TTL-1;assert.equal(await cache.load('raid',fetcher,validate),1);time++;
 assert.equal(await cache.load('raid',fetcher,validate),2);assert.equal(calls,2);
 assert.equal(await cache.load('reparsed-id',fetcher,validate),3);assert.equal(calls,3);
 records.set('v1:broken',{storedAt:time,payload:{instance:{},compressed:new Uint8Array()}});
 assert.equal(await cache.load('broken',fetcher,validate),4);
 const before=writes;await assert.rejects(cache.load('invalid',async()=>({instance:{},compressed:new Uint8Array()}),validate));assert.equal(writes,before);assert(!records.has('v1:invalid'));
 let release;const gate=new Promise(r=>release=r);const slow=async()=>{calls++;await gate;return {instance:{id:'concurrent',revision:calls},compressed:new Uint8Array()};};
 const a=cache.load('same',slow,validate),b=cache.load('same',slow,validate);release();assert.equal(await a,await b);assert.equal(calls,5);
 const unavailable=C.create({read:async()=>{throw Error('Private mode');},write:async()=>{throw Error('Quota');}},()=>time);
 assert.equal(await unavailable.load('uncached',fetcher,validate),6);
 await assert.rejects(cache.load('../bad',fetcher,validate),/Invalid raid/);
 console.log('Chronicle cache: reuse, seven-day expiry, new instance IDs, corrupt entries, concurrent loads and storage failures passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
