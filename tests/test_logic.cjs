// Browser-independent DOM fixture tests for site.js; no network calls.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const js=fs.readFileSync(require('node:path').join(__dirname,'../assets/site.js'),'utf8');
class Element{
  constructor(props={}){Object.assign(this,{dataset:{},children:[],style:{},hidden:false,textContent:'',handlers:{},attrs:{}},props);}
  append(child){this.children.push(child);child.parentElement=this;}
  appendChild(child){this.append(child);}
  setAttribute(k,v){this.attrs[k]=v;}
  addEventListener(k,fn){(this.handlers[k]??=[]).push(fn);}
  trigger(k,event={}){for(const fn of this.handlers[k]||[])fn(event);}
  querySelectorAll(q){return this.children;}
  remove(){this.removed=true;}
  set innerHTML(v){this.children=[new Element(),new Element()];}
}
function fixture(ga='',stored=null){
  const card=(id,cat,aud)=>new Element({id:'product-'+id,dataset:{cat,aud}});
  const cards=[card('ekado100','語彙を増やす','家庭|支援者'),card('dokohen','伝える力を育てる','家庭|支援者'),card('asobi53','保護者向けの本','家庭'),card('ehon-method','絵本・読み聞かせ','家庭|支援者'),card('dokodoko','絵本・読み聞かせ','家庭'),card('hiragana-card','語彙を増やす','家庭'),card('symbol1000','視覚支援','家庭|支援者'),card('sst-card','伝える力を育てる','支援者')];
  const ids={...Object.fromEntries(cards.map(c=>[c.id,c])),'product-grid':new Element({children:cards}),'cat-filters':new Element({hidden:true}),'aud-filters':new Element({hidden:true}),'result-count':new Element(),'empty-msg':new Element({hidden:true}),'sim-price':new Element({value:'3000'}),'sim-count':new Element({value:'30'}),'sim-rate':new Element({value:'0.03'}),'sim-price-val':new Element(),'sim-count-val':new Element(),'sim-amount':new Element(),'sim-year':new Element(),'analytics-reset':new Element({hidden:true}),'analytics-status':new Element()};
  const compare=new Element({hash:'#product-ekado100'});
  const handlers={},head=new Element(),body=new Element();
  const document={title:'test',head,body,getElementById:k=>ids[k]||null,createElement:()=>new Element(),querySelectorAll:q=>q.startsWith('#compare')?[compare]:q.startsWith('#cat-filters')?ids['cat-filters'].children:q.startsWith('#aud-filters')?ids['aud-filters'].children:[],addEventListener:(k,fn)=>{handlers[k]=fn;}};
  const storage=new Map();if(stored!==null)storage.set('kotoba-analytics-consent',stored);
  const localStorage={getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)};
  let reloads=0;const location={origin:'http://localhost',pathname:'/',reload:()=>reloads++};
  const window={KOTOBA_CONFIG:{ga4MeasurementId:ga}};
  vm.runInNewContext(js,{window,document,localStorage,location,console});
  const click=(id,label)=>ids[id].children.find(b=>b.textContent===label).trigger('click');
  return {ids,cards,click,compare,window,head,body,handlers,storage,get reloads(){return reloads;}};
}
{
  const f=fixture();
  assert.equal(f.cards.filter(c=>!c.hidden).length,8);
  assert.equal(f.ids['cat-filters'].hidden,false);
  f.click('cat-filters','視覚支援');assert.equal(f.cards.filter(c=>!c.hidden).length,1);
  f.click('cat-filters','保護者向けの本');f.click('aud-filters','支援者');
  assert.equal(f.cards.filter(c=>!c.hidden).length,0);assert.equal(f.ids['empty-msg'].hidden,false);
  f.compare.trigger('click');assert.equal(f.cards.filter(c=>!c.hidden).length,8);
  assert.equal(f.ids['cat-filters'].children[0].attrs['aria-pressed'],'true');
  assert.equal(f.ids['sim-amount'].textContent,'2,700円');
  f.ids['sim-rate'].value='0.08';f.ids['sim-rate'].trigger('change');
  assert.equal(f.ids['sim-amount'].textContent,'7,200円');
  assert.equal(f.head.children.length,0);
}
{
  const f=fixture('G-TEST123');
  assert.equal(f.head.children.length,0);assert.equal(f.body.children.length,1);
  f.body.children[0].children[1].trigger('click');
  assert.equal(f.storage.get('kotoba-analytics-consent'),'no');assert.equal(f.head.children.length,0);
  f.ids['analytics-reset'].trigger('click');assert.equal(f.storage.has('kotoba-analytics-consent'),false);assert.equal(f.reloads,1);
}
{
  const f=fixture('G-TEST123');
  f.body.children[0].children[0].trigger('click');
  assert.equal(f.storage.get('kotoba-analytics-consent'),'yes');assert.equal(f.head.children.length,1);
  assert.ok(f.window.dataLayer.some(e=>e[0]==='event'&&e[1]==='page_view'));
  const a={dataset:{asin:'486362865X',placement:'finder-button'}};
  f.handlers.click({target:{closest:()=>a}});
  assert.ok(f.window.dataLayer.some(e=>e[0]==='event'&&e[1]==='affiliate_click'&&e[2].asin==='486362865X'));
}
{
  const f=fixture('G-TEST123','no');assert.equal(f.head.children.length,0);assert.equal(f.body.children.length,0);
}
console.log('PASS: filter 8→1→0→8, comparison reset, simulator, default no GA, refuse/consent/change, affiliate click event (mock DOM).');
