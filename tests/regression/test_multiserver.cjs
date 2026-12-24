const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'../..'),S=require('../../analyzer/chronicle-source.js'),C=require('../../analyzer/chronicle-cache.js');
(async()=>{
 for(const host of S.hosts){const target=S.parse('https://'+host+'/instances/same-id?test=1');assert.equal(target.chronicleHost,host);assert.equal(S.url(target),'https://'+host+'/instances/same-id');}
 assert.equal(S.parse('old-id').chronicleHost,S.defaultHost);assert.equal(S.url({slug:'legacy'}),'https://octo.chronicleclassic.com/instances/legacy');
 for(const value of ['https://evil.test/instances/a','https://capy.chronicleclassic.com.evil.test/instances/a','http://capy.chronicleclassic.com/instances/a','https://capy.chronicleclassic.com:444/instances/a','https://u:p@capy.chronicleclassic.com/instances/a','https://capy.chronicleclassic.com/modules/a'])assert.throws(()=>S.parse(value));
 const records=new Map(),cache=C.create({read:async k=>records.get(k),write:async(k,v)=>records.set(k,v)},()=>12345);let calls=0;
 const payload=host=>async()=>{calls++;return {instance:{host},compressed:new Uint8Array()};};
 const values=await Promise.all(S.hosts.map(h=>cache.load('same-id',payload(h),async p=>p.instance.host,null,h)));
 assert.deepEqual(values,S.hosts);assert.equal(calls,4);assert.equal(records.size,4);
 for(const host of S.hosts)assert.equal(await cache.load('same-id',payload(host),async p=>p.instance.host,null,host),host);
 assert.equal(calls,4);assert(!S.same({chronicleHost:S.hosts[1]},{}));
 // Exercise the actual worker with one deterministic raid payload on all origins.
 const fetched=[],messages=[],context=vm.createContext({console,TextEncoder,TextDecoder,AbortController,setTimeout,clearTimeout,Uint8Array,URL,ORCSource:S,ORCChronicleCache:cache,
  ORCShared:{catalog:()=>({items:{},itemNames:{}})},ORCChronicle:{bounded:async body=>body,decode:async()=>[],summarize:instance=>({name:instance.name,rows:[]})},
  importScripts:()=>{},self:{postMessage:m=>messages.push(m)},fetch:async url=>{fetched.push(url);return url.startsWith('../')?{ok:true,text:async()=>''}:{ok:true,body:new TextEncoder().encode(JSON.stringify({name:'Shared test raid'}))};}});
 vm.runInContext(fs.readFileSync(root+'/analyzer/worker.js','utf8'),context);
 for(const host of S.hosts){await context.self.onmessage({data:{id:host,type:'raid',slug:'worker-raid',chronicleHost:host}});const result=messages.find(m=>m.id===host&&m.result)?.result;assert.equal(result?.chronicleHost,host);assert.equal(result.slug,'worker-raid');assert(fetched.includes('https://'+host+'/api/external/v1/raidlogs/instances/worker-raid/events/consume'));}
 const count=fetched.length;await context.self.onmessage({data:{id:'bad',type:'raid',slug:'worker-raid',chronicleHost:'evil.test'}});assert.equal(fetched.length,count);assert(messages.find(m=>m.id==='bad').error);
 console.log('Multi-server parsing, legacy origins, isolated concurrent caches, worker routing and host rejection passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
