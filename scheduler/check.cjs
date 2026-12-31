const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
let now=1798718820, calls=0, triggers=0, error=false;
const state={GITHUB_TOKEN:'fixture'};
const ledger={files:{},end:1799924617};
const context={
  Date:{now:()=>now*1000},
  console,
  LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},
  PropertiesService:{getScriptProperties:()=>({
    getProperty:k=>state[k],setProperty:(k,v)=>state[k]=v,deleteProperty:k=>delete state[k]
  })},
  ScriptApp:{
    getProjectTriggers:()=>Array.from({length:triggers},()=>({getHandlerFunction:()=>'tick'})),
    deleteTrigger:()=>triggers--,
    newTrigger:()=>({timeBased:()=>({everyMinutes:n=>({create(){assert.equal(n,5);triggers++}})})})
  },
  UrlFetchApp:{fetch(url,opts){
    assert.equal(opts.followRedirects,false);
    if(url.includes('raw.githubusercontent.com')){
      assert.equal(opts.headers,undefined);
      return {getResponseCode:()=>200,getContentText:()=>JSON.stringify(ledger)};
    }
    assert.equal(opts.headers.Authorization,'Bearer fixture');
    if(opts.method==='post'){
      assert.equal(JSON.parse(opts.payload).ref,'main');
      assert.ok(url.endsWith('/monitor.yml/dispatches'));
      calls++;
      return {getResponseCode:()=>error?403:204};
    }
    return {getResponseCode:()=>200,getContentText:()=>JSON.stringify({state:'active',path:'.github/workflows/monitor.yml'})};
  }}
};
vm.runInNewContext(fs.readFileSync(__dirname+'/Code.gs','utf8'),context);
context.install();context.install();
assert.equal(triggers,1);assert.equal(calls,1);
now+=900;context.tick();assert.equal(calls,2);
now+=1800;ledger.files[Math.floor((now-420)/1800)]='hash';context.tick();assert.equal(calls,2);
now+=1800;error=true;assert.throws(()=>context.tick(),/403/);
error=false;context.tick();assert.equal(calls,4);
now=ledger.end;context.tick();assert.equal(calls,5);
ledger.final=true;context.tick();assert.equal(triggers,0);assert.equal(state.GITHUB_TOKEN,undefined);
console.log('OK');
