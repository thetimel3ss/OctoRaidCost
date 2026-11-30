'use strict';
// Only these public Chronicle origins may receive raid requests.
const ORCSource=(()=>{
 const hosts=['octo','capy','ravencraft','lunatic'].map(name=>name+'.chronicleclassic.com');
 const defaultHost=hosts[0];
 function host(value=defaultHost){if(!hosts.includes(value))throw Error('Unsupported Chronicle server');return value;}
 function parse(value){
  const text=String(value||'').trim();let slug=text,server=defaultHost;
  if(text.includes('://')){
   const url=new URL(text);server=host(url.hostname);
   if(url.protocol!=='https:'||url.port||url.username||url.password)throw Error('Use an HTTPS Chronicle raid URL');
   slug=url.pathname.match(/^\/instances\/([\w-]+)\/?$/)?.[1];
  }
  if(!/^[-\w]{1,80}$/.test(slug||''))throw Error('Invalid raid URL');
  return {slug,chronicleHost:server};
 }
 function origin(raid){return 'https://'+host(raid?.chronicleHost||defaultHost);}
 function url(raid){return origin(raid)+'/instances/'+encodeURIComponent(raid.slug);}
 function same(a,b){return host(a?.chronicleHost||defaultHost)===host(b?.chronicleHost||defaultHost);}
 return {hosts,defaultHost,host,parse,origin,url,same};
})();
if(typeof module!=='undefined')module.exports=ORCSource;
