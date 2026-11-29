/* Atlas Urbano — portal acadêmico de capítulos e subtópicos do README. */
(()=>{
 "use strict";
 const data=window.ATLAS_README;
 if(!data||!Array.isArray(data.chapters))return;
 const $=id=>document.getElementById(id);
 const repo="https://github.com/BrenoBragaGalvao/mestrado-arvores-urbanas";
 const labels={"1": "Objetivos", "2": "Áreas e dados", "3": "Fluxograma", "4": "Árvores e gramíneas", "5": "Porte e rede elétrica", "6": "Discussão", "7": "Conclusões", "8": "Dados e código", "9": "Referências", "10": "Experimentos históricos"};
 const summaries={"1": "Problema de pesquisa, objetivos e relação entre as duas propostas.", "2": "Quatro imagens no RS, referências temáticas e dados auxiliares.", "3": "Da segmentação à estimativa de porte e à seleção junto à rede aérea.", "4": "Oito classificadores, brilho HSV, bordas Canny e NDVI.", "5": "Campo na Candangolândia, CHMv2, alometria e mapas regionais.", "6": "Evidências de desempenho e alcance das estimativas.", "7": "Resultados sustentados pelos experimentos e validações pendentes.", "8": "Notebooks, mapas, tabelas e registros de execução.", "9": "Publicações, sensores, produtos de altura e cadastros da rede.", "10": "Configurações anteriores e tabelas comparativas da Área 1."};
 const children={};
 const widgets={"sec-4-3":"widget-features","sec-4-4":"widget-classifiers","sec-5-4":"widget-mae","sec-5-5":"widget-points"};
 const symbols=["◈","◇","▤","∿","✓","▣"];
 const pages=new Map([["inicio",{id:"inicio",title:"Início",number:0}]]);
 for(const chapter of data.chapters){pages.set(chapter.id,{...chapter,kind:"chapter",chapter});for(const p of chapter.pages)pages.set(p.id,{...p,kind:"subtopic",chapter});}
 const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 const ICONS={
  0:'<path d="m3 10 9-7 9 7"/><path d="M5 9v11h14V9M9 20v-7h6v7"/>',
  1:'<path d="M3 19V6l7-3 7 3v13"/><path d="m10 3 0 16M17 8l4-2v13M3 19h18"/>',
  2:'<path d="M12 22v-7"/><path d="M5 22h14M5 15l7-12 7 12H5Z"/><path d="M7 18h10"/>',
  3:'<path d="m3 17 6-6 4 3 8-9"/><path d="M15 5h6v6"/><path d="M3 21h18"/>',
  4:'<path d="M12 22v-7"/><path d="M12 15C6 15 4 12 4 7c6 0 8 3 8 8Z"/><path d="M12 15c0-5 2-8 8-8 0 5-2 8-8 8Z"/>',
  5:'<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  6:'<rect x="3" y="4" width="18" height="16" rx="3"/><path d="m9 9-3 3 3 3m6-6 3 3-3 3"/>'
 };
 function icon(number){
  return '<svg class="nav-icon" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(ICONS[number]||ICONS[0])+'</svg>';
 }
 function navigation(){
  const blocks=['<a class="sidebar-home-link portal-nav-link" href="#inicio" data-link="inicio"><span class="home-icon" aria-hidden="true">'+icon(0)+'</span><span>Início</span></a>'];
  const home=[];
  for(const [i,ch] of data.chapters.entries()){
   const id=ch.id,num=String(ch.number).padStart(2,"0");
   blocks.push('<div class="sidebar-group" data-group="'+num+'"><div class="sidebar-group-head"><a class="sidebar-chapter-link portal-nav-link" data-link="'+id+'" href="#'+id+'"><span class="chapter-index">'+icon(ch.number)+'</span><span class="chapter-label">'+esc(labels[ch.number])+'</span></a>'+(ch.pages.length?'<button type="button" class="chapter-toggle" aria-label="Mostrar subtópicos de '+esc(labels[ch.number])+'" aria-expanded="false">⌄</button>':'')+'</div>');
   if(ch.pages.length){blocks.push('<div class="sidebar-subtopics">');for(const p of ch.pages)blocks.push('<a href="#'+p.id+'" class="sidebar-subtopic-link portal-nav-link" data-link="'+p.id+'"><span>'+esc(p.number)+'</span><b>'+esc(children[p.id]||p.title)+'</b></a>');blocks.push("</div>");}
   blocks.push("</div>");
   home.push('<a class="home-chapter-card" href="#'+id+'"><div class="chapter-card-head"><span>'+num+' / CAPÍTULO</span><i aria-hidden="true">'+(symbols[i]||"◇")+'</i></div><h3>'+esc(labels[ch.number])+'</h3><p>'+esc(summaries[ch.number])+'</p><div class="chapter-card-foot"><span>'+(ch.pages.length?ch.pages.length+" subtópicos":"Abrir capítulo")+'</span><strong aria-hidden="true">→</strong></div></a>');
  }
  $("sidebar-nav").innerHTML=blocks.join("");$("home-chapters").innerHTML=home.join("");
  document.querySelectorAll(".chapter-toggle").forEach(b=>b.addEventListener("click",()=>{const g=b.closest(".sidebar-group");const open=!g.classList.contains("expanded");g.classList.toggle("expanded",open);b.setAttribute("aria-expanded",String(open));}));
 }
 function sections(){
  const result=[];
  for(const ch of data.chapters){
   const num=String(ch.number).padStart(2,"0");
   const overview=ch.html.trim()?ch.html:"<p>"+esc(summaries[ch.number])+"</p>";
   const tiles=ch.pages.length?'<div class="chapter-index-heading">EXPLORE OS SUBTÓPICOS</div><div class="chapter-index-grid">'+ch.pages.map(p=>'<a href="#'+p.id+'" class="chapter-subcard"><span>'+esc(p.number)+'</span><strong>'+esc(children[p.id]||p.title)+'</strong><em aria-hidden="true">↗</em></a>').join("")+"</div>":"";
   result.push('<section class="portal-view chapter-view" data-view="'+ch.id+'" id="page-'+ch.id+'" hidden><div class="chapter-topline"><span>CAPÍTULO '+num+' / 10</span><span>DOCUMENTAÇÃO DA PESQUISA</span></div><div class="chapter-title-block"><span class="chapter-eyebrow">TÓPICO '+num+'</span><h1>'+esc(labels[ch.number])+'</h1><p>'+esc(summaries[ch.number])+'</p></div><div class="chapter-source"><span>Conteúdo fundamentado no README do repositório</span><a href="'+repo+'/blob/feature/validacao-geografica-externa/README.md#'+ch.id+'" target="_blank" rel="noopener noreferrer">Ler no GitHub ↗</a></div><article class="readme-article">'+overview+'</article>'+tiles+'</section>');
   for(const p of ch.pages){
    result.push('<section class="portal-view chapter-view subtopic-view" data-view="'+p.id+'" id="page-'+p.id+'" hidden><div class="chapter-topline"><span>CAPÍTULO '+num+' / 10</span><span>'+esc(labels[ch.number]).toUpperCase()+'</span></div><div class="chapter-title-block"><span class="chapter-eyebrow">SUBTÓPICO '+esc(p.number)+'</span><h1>'+esc(p.title)+'</h1></div><div class="chapter-source"><a href="#'+ch.id+'">← Todos os subtópicos de '+esc(labels[ch.number])+'</a><a href="'+repo+'/blob/feature/validacao-geografica-externa/README.md#'+p.id+'" target="_blank" rel="noopener noreferrer">Consultar no README ↗</a></div><div class="subtopic-lead"><span>DOCUMENTAÇÃO DO TÓPICO '+esc(p.number)+'</span><p>'+esc(summaries[ch.number])+'</p></div><article class="readme-article">'+p.html+'</article><div class="widget-mount" id="mount-'+p.id+'"></div><div class="end-nav"><a href="#'+ch.id+'">← Voltar para '+esc(labels[ch.number])+'</a></div></section>');
   }
  }
  $("chapter-pages").innerHTML=result.join("\n");
  for(const [page,widgetId] of Object.entries(widgets)){
   const widget=$(widgetId),mount=$("mount-"+page);
   if(widget&&mount){widget.removeAttribute("hidden");mount.appendChild(widget);}
  }
 }
 let active="inicio";
 function closeMenu(){$("sidebar").classList.remove("open");$("sidebar-scrim").hidden=true;$("sidebar-toggle").setAttribute("aria-expanded","false");document.body.classList.remove("menu-open");}
 function openMenu(){$("sidebar").classList.add("open");$("sidebar-scrim").hidden=false;$("sidebar-toggle").setAttribute("aria-expanded","true");document.body.classList.add("menu-open");$("sidebar-close").focus();}
 function activate(id){
  const next=pages.has(id)?id:"inicio",old=$("page-"+active),current=$("page-"+next);
  if(old)old.hidden=true;if(current)current.hidden=false;active=next;
  document.querySelectorAll("[data-link]").forEach(el=>{const selected=el.getAttribute("data-link")===next;el.classList.toggle("active",selected);if(selected)el.setAttribute("aria-current","page");else el.removeAttribute("aria-current");});
  const entry=pages.get(next),chapter=entry?.chapter;
  document.querySelectorAll(".sidebar-group").forEach(g=>{
   const same=chapter&&g.dataset.group===String(chapter.number).padStart(2,"0");
   if(same)g.classList.add("expanded");g.classList.toggle("active-group",!!same);
   const toggle=g.querySelector(".chapter-toggle");if(toggle)toggle.setAttribute("aria-expanded",String(g.classList.contains("expanded")));
  });
  const text=next==="inicio"?"Início":entry.kind==="chapter"?labels[entry.number]:entry.number+" · "+(children[next]||entry.title);
  $("breadcrumb-current").textContent=text;document.title=text+" | Atlas Urbano";
  window.scrollTo({top:0,behavior:"instant"});closeMenu();
  window.dispatchEvent(new CustomEvent("atlas:page-change",{detail:{id:next}}));
 }
 const aliases={"topico-1": "sec-2", "topico-2": "sec-4-1", "topico-3": "sec-4", "topico-4": "sec-5", "topico-5": "sec-7", "topico-6": "sec-8", "topico-1-1": "sec-2-2", "topico-1-2": "sec-2-2", "topico-2-1": "sec-4-1", "topico-2-2": "sec-5-1", "topico-2-3": "sec-3-1", "topico-3-1": "sec-3", "topico-3-2": "sec-4-2", "topico-3-3": "apendice", "topico-3-4": "sec-4-3", "topico-3-5": "sec-4-5", "topico-3-6": "sec-4-6", "topico-3-7": "sec-4-4", "topico-3-8": "sec-4-2", "topico-3-9": "apendice", "topico-4-1": "sec-5-3", "topico-4-2": "sec-5-4", "topico-4-3": "sec-5-3", "topico-4-4": "sec-5-4", "topico-4-5": "sec-5-5", "topico-4-6": "sec-5-7"};
 function route(){let id=location.hash.slice(1);try{id=decodeURIComponent(id)}catch{}const dest=aliases[id]||data.anchors[id]||id;activate(dest||"inicio");if(data.anchors[id])document.getElementById(id)?.scrollIntoView();}
 function init(){
  navigation();sections();
  $("sidebar-toggle").addEventListener("click",()=>{$("sidebar").classList.contains("open")?closeMenu():openMenu();});
  $("sidebar-close").addEventListener("click",closeMenu);
  $("sidebar-scrim").addEventListener("click",closeMenu);
  window.addEventListener("hashchange",route);
  document.addEventListener("keydown",e=>{if(e.key==="Escape")closeMenu();});
  route();
 }
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();

