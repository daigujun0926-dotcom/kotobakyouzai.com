"use strict";
(function(){
  const grid=document.getElementById("product-grid");
  if(grid){
    const cards=[...grid.querySelectorAll(".product")], state={cat:"すべて",aud:"すべて"};
    const cats=["すべて","語彙を増やす","伝える力を育てる","視覚支援","絵本・読み聞かせ","保護者向けの本"];
    const auds=["すべて","家庭","支援者"];
    const count=document.getElementById("result-count"),empty=document.getElementById("empty-msg");
    function render(){
      let n=0;
      cards.forEach(c=>{const visible=(state.cat==="すべて"||c.dataset.cat===state.cat)&&(state.aud==="すべて"||c.dataset.aud.split("|").includes(state.aud));c.hidden=!visible;if(visible)n++;});
      count.textContent=n+"件の教材を表示しています";empty.hidden=n!==0;empty.style.display=n===0?"block":"none";
    }
    function filters(id,items,key){
      const box=document.getElementById(id);
      items.forEach(item=>{const b=document.createElement("button");b.type="button";b.className="chip";b.textContent=item;b.setAttribute("aria-pressed",String(state[key]===item));
        b.addEventListener("click",()=>{state[key]=item;box.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x.textContent===item)));render();});box.append(b);});box.hidden=false;
    }
    filters("cat-filters",cats,"cat");filters("aud-filters",auds,"aud");render();
    // Comparison links reveal the target if filters currently hide it.
    document.querySelectorAll('#compare-body a[href^="#product-"]').forEach(a=>a.addEventListener("click",()=>{const target=document.getElementById(a.hash.slice(1));if(target&&target.hidden){state.cat=state.aud="すべて";["cat-filters","aud-filters"].forEach(id=>document.querySelectorAll("#"+id+" button").forEach(b=>b.setAttribute("aria-pressed",String(b.textContent==="すべて"))));render();}}));
  }
  document.querySelectorAll(".product-img img,.pick-img img").forEach(im=>{const fail=()=>{im.hidden=true;if(im.parentElement.classList.contains("pick-img"))im.parentElement.hidden=true;};im.addEventListener("error",fail);if(im.complete&&im.naturalWidth===0)fail();});
  const p=document.getElementById("sim-price"),c=document.getElementById("sim-count"),r=document.getElementById("sim-rate");
  if(p&&c&&r){function sim(){const m=Math.round(+p.value*+c.value*+r.value);document.getElementById("sim-price-val").textContent=(+p.value).toLocaleString("ja-JP")+"円";document.getElementById("sim-count-val").textContent=c.value+"件";document.getElementById("sim-amount").textContent=m.toLocaleString("ja-JP")+"円";document.getElementById("sim-year").textContent="年換算 約"+(m*12).toLocaleString("ja-JP")+"円";}[p,c,r].forEach(x=>{x.addEventListener("input",sim);x.addEventListener("change",sim);});sim();}
  // Google Analytics: opt-in only; no script or events before consent.
  const id=window.KOTOBA_CONFIG?.ga4MeasurementId||"", key="kotoba-analytics-consent";
  const reset=document.getElementById("analytics-reset"),status=document.getElementById("analytics-status");
  if(!/^G-[A-Z0-9]+$/.test(id)){if(status)status.textContent="現在、アクセス解析は設定されていません。";return;}
  function read(){try{return localStorage.getItem(key);}catch{return null;}}
  function write(v){try{localStorage.setItem(key,v);}catch{}}
  function enable(){
    if(window.__kotobaAnalyticsActive)return;
    window.__kotobaAnalyticsActive=true;
    window["ga-disable-"+id]=false;window.dataLayer=window.dataLayer||[];
    window.gtag=function(){window.dataLayer.push(arguments);};
    const s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+encodeURIComponent(id);document.head.append(s);
    window.gtag("js",new Date());
    window.gtag("config",id,{page_location:location.origin+location.pathname,send_page_view:false,allow_google_signals:false,allow_ad_personalization_signals:false});
    window.gtag("event","page_view",{page_location:location.origin+location.pathname,page_title:document.title});
  }
  function setStatus(){if(status)status.textContent=read()==="yes"?"アクセス解析に同意済みです。":"アクセス解析は無効です。";if(reset)reset.hidden=read()===null;}
  let notice;
  function promptConsent(){
    if(notice)return;
    notice=document.createElement("aside");notice.className="card analytics-notice";notice.setAttribute("aria-label","アクセス解析の選択");
    notice.innerHTML='<p>サイト改善のため、任意でアクセス解析を利用します。<a href="/privacy/">詳細はこちら</a></p><button type="button" class="btn btn-primary">同意する</button><button type="button" class="btn btn-ghost">同意しない</button>';
    const [yes,no]=notice.querySelectorAll("button");yes.addEventListener("click",()=>{write("yes");notice.remove();notice=null;enable();setStatus();});no.addEventListener("click",()=>{write("no");notice.remove();notice=null;setStatus();});document.body.append(notice);
  }
  if(read()==="yes")enable();else if(read()!=="no")promptConsent();
  if(reset)reset.addEventListener("click",()=>{try{localStorage.removeItem(key);}catch{}window["ga-disable-"+id]=true;window.__kotobaAnalyticsActive=false;location.reload();});
  setStatus();
  document.addEventListener("click",event=>{const a=event.target.closest("a[data-asin]");if(!a||!window.__kotobaAnalyticsActive||typeof window.gtag!=="function")return;window.gtag("event","affiliate_click",{asin:a.dataset.asin,placement:a.dataset.placement||"unknown",page_path:location.pathname});});
})();
