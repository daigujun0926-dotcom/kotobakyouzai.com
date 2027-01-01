// Exercise the current inline catalog controller against a deterministic DOM fixture.
const fs = require("node:fs"), vm = require("node:vm"), assert = require("node:assert/strict");
const source = fs.readFileSync(require("node:path").join(__dirname,"../index.html"),"utf8");
const script = [...source.matchAll(/<script>([\s\S]*?)<\/script>/g)].at(-1)[1];
const unescape = v=>v.replaceAll("&quot;",'"').replaceAll("&lt;","<").replaceAll("&gt;",">").replaceAll("&amp;","&");
const attr = line=>Object.fromEntries([...line.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],unescape(m[2])]));
class E {
  constructor(props={}){Object.assign(this,{id:"",textContent:"",value:"",style:{},dataset:{},children:[],handlers:{},attrs:{},hidden:false,classList:{contains:()=>false}},props);}
  appendChild(el){this.children.push(el);return el;}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,fn){(this.handlers[k]??=[]).push(fn);}
  trigger(k){for(const fn of this.handlers[k]||[])fn();}
  querySelector(){return null;}
  querySelectorAll(){return this.children;}
}
const cards=[...source.matchAll(/<article class="product"[^>]+>/g)].map(m=>{
  const a=attr(m[0]);
  return new E({id:a.id,dataset:{cat:a["data-cat"],aud:a["data-aud"],name:a["data-name"],maker:a["data-maker"],description:a["data-description"]},classList:{contains:x=>x==="product"}});
});
const rows=[...source.matchAll(/<tr data-product-id="([^"]+)"/g)].map(m=>new E({dataset:{productId:m[1]}}));
const details=cards.map(c=>new E({hash:"#"+c.id}));
const ids=Object.fromEntries(cards.map(c=>[c.id,c]));
["product-grid","result-count","empty-msg","compare-empty","catalog-query","catalog-more","compare-more","cat-filters","aud-filters","catalog-controls","catalog-reset","sim-price","sim-count","sim-rate","sim-price-val","sim-count-val","sim-amount","sim-year"].forEach(id=>ids[id]=new E({id}));
ids["product-grid"].children=cards;
ids["sim-price"].value="3000";ids["sim-count"].value="30";ids["sim-rate"].value="0.03";
const getElementById=id=>ids[id]||null;
const document={getElementById,createElement:()=>new E(),querySelectorAll:s=>{
  if(s==="#compare-body tr")return rows;
  if(s===".compare-detail")return details;
  if(s==="#cat-filters .chip")return ids["cat-filters"].children;
  if(s==="#aud-filters .chip")return ids["aud-filters"].children;
  return [];
}};
const window=new E(),location={hash:""};
vm.runInNewContext(script,{document,window,location});
const visible=()=>cards.filter(x=>!x.hidden);
function sync(n){assert.equal(visible().length,n);assert.deepEqual(rows.filter(x=>!x.hidden).map(x=>x.dataset.productId),visible().map(x=>x.id));}
const click=(id,label)=>ids[id].children.find(x=>x.textContent===label).trigger("click");
const query=value=>{ids["catalog-query"].value=value;ids["catalog-query"].trigger("input");};
sync(12);assert.match(ids["result-count"].textContent,/30件中 12件/);
ids["catalog-more"].trigger("click");sync(24);
ids["compare-more"].trigger("click");sync(30);assert.equal(ids["catalog-more"].hidden,true);
ids["catalog-reset"].trigger("click");sync(12);
click("cat-filters","時間・生活の見通し");sync(5);
query("ソニック タイマー");sync(2);
click("aud-filters","支援者");sync(2);
query("全く存在しない商品");sync(0);assert.equal(ids["empty-msg"].style.display,"block");assert.equal(ids["compare-empty"].style.display,"block");
ids["catalog-reset"].trigger("click");sync(12);assert.equal(ids["catalog-query"].value,"");
query("ＬＶ－３０６２");sync(1);assert.equal(visible()[0].id,"product-asin-b07x3tvjm8");
ids["catalog-reset"].trigger("click");sync(12);location.hash="#product-asin-4893094319";window.trigger("hashchange");sync(30);
assert.equal(ids["sim-amount"].textContent,"2,700円");
console.log("PASS: initial 12/30, pagination, synced table, category/audience/search, empty/reset, normalized search, deep link and existing simulator.");
