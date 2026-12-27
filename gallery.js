'use strict';
const $=id=>document.getElementById(id), all=s=>[...document.querySelectorAll(s)],D=window.FRAMES, ROOT=document.body.dataset.root;
const paths={
 search:'M21 21l-5-5 M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
 layers:'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
 close:'M6 6l12 12 M18 6L6 18',help:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9a3 3 0 1 1 4 2.8q-1 .3-1 2 M12 17h.01',
 left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',down:'M6 9l6 6 6-6',menu:'M3 6h18 M3 12h18 M3 18h18',
 film:'M4 3h16q1 0 1 1v16q0 1-1 1H4q-1 0-1-1V4q0-1 1-1z M7 3v18 M17 3v18 M7 12h10 M3 8h4 M17 8h4 M3 16h4 M17 16h4',
 columns:'M4 4h16q1 0 1 1v14q0 1-1 1H4q-1 0-1-1V5q0-1 1-1Z M12 4v16',
 grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 swipe:'M12 2v20 M7 5H3v14h4 M17 5h4v14h-4 M5 12h2 M17 12h2',handle:'M8.5 7l-5 5 5 5 M15.5 7l5 5-5 5',
 doc:'M5 3h10l4 4v14H5z M14 3v5h5 M9 12h6 M9 16h6',
 expand:'M3 9V4h5 M16 4h5v5 M21 15v5h-5 M8 20H3v-5',
 minus:'M5 12h14',plus:'M5 12h14 M12 5v14',
 save:'M12 3v12 M6 10l6 6 6-6 M4 16v5h16v-5',
};
const ic=(n,z=18)=>`<svg width="${z}" height="${z}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${paths[n]}"/></svg>`;
all('[data-icon]').forEach(b=>b.innerHTML=ic(b.dataset.icon));
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const btn=(a,v,label,cls='',extra='')=>`<button data-act="${a}" data-v="${esc(v)}" class="${cls}" ${extra}>${label}</button>`;
const square=(a,v,icon,label,off=false)=>btn(a,v,ic(icon),'square',`aria-label="${label}" title="${label}" ${off?'disabled':''}`);
const choice=(a,v,label,on)=>btn(a,v,label,on?'sel':'',`aria-pressed="${on}"`);
const pick=(act,sel,opts,label)=>`<label class="pick"><select data-select="${act}" aria-label="${label}">${opts.map(([v,t])=>`<option value="${esc(v)}" ${v===sel?'selected':''}>${esc(t)}</option>`).join('')}</select>${ic('down',16)}</label>`;
const img=(f,alt,lazy=false,cl='')=>`<img class="${cl}" src="${ROOT+f}" alt="${esc(alt)}" draggable="false" ${lazy?'loading="lazy"':''}>`;
const labels={text:'文本生成',images:'三图参考',0:'无代码',1:'仅首稿',2:'逐轮补线',E1:'自画首稿',E2:'逐轮自画'};
const routes={B:'逐层细化',C:'向外纠偏',D:'局部展开',base:'基线'};
const conds=['text','images',...['B','C','D'].flatMap(p=>['0','1','2','E1','E2'].map(t=>p+t))];
const desc=c=>labels[route(c)==='base'?c:c.slice(1)];
function route(c){return /^[BCD]/.test(c)?c[0]:'base'}
const short=['应县木塔','赵州桥','祈年殿','承启楼','阿布辛拜勒','罗马万神殿','宫岛大鸟居','埃皮达鲁斯','李子坝','悉尼港','黄山','优胜美地','阿姆斯特朗','居里夫人','梅兰芳','刘翔','天工开物','御制耕织图','王祯筒车','达·芬奇手稿'];
const modes={flow:['film','逐轮浏览'],compare:['columns','组间对比'],final:['grid','终图总览']};
let s,tasks,task,chain,row,available,options,leftItem,rightItem,lightList=[],li=0;
function loadHash(){
 const a=new URLSearchParams(location.hash.slice(1));
 s={q:a.get('q')||'Q03',batch:a.get('set')==='pilot'?'pilot':'full',
 mode:Object.hasOwn(modes,a.get('view'))?a.get('view'):'flow',c:a.get('arm')||'B2',n:parseInt(a.get('r'))||2,
 source:a.get('src')||'guide',swipe:a.get('slide')==='1',cols:(a.get('cols')||'').split(',').filter(Boolean).slice(0,3),showDraft:a.get('draft')==='1'};
 $('search').value='';paint(true)
}
function save(){
 const a=new URLSearchParams({q:s.q,arm:s.c,r:s.n,view:s.mode});
 if(s.batch==='pilot')a.set('set','pilot');
 if(s.mode==='flow'){a.set('src',s.source);if(s.swipe)a.set('slide','1')}
 if(s.mode==='compare'){a.set('cols',s.cols.join(','));if(s.showDraft)a.set('draft','1')}
 try{history.replaceState(null,'','#'+a.toString())}catch{}
}
const get=c=>D[s.batch][s.q+'-'+c];
const conditionList=()=>available.map(c=>[c,c+' · '+desc(c)]);
function context(){
 tasks=D.cases.filter(t=>conds.some(c=>D[s.batch][t.id+'-'+c]));
 task=tasks.find(t=>t.id===s.q)||tasks.find(t=>t.id==='Q03')||tasks[0];s.q=task.id;
 available=conds.filter(c=>get(c));
 if(!available.includes(s.c))s.c=available.find(c=>c.endsWith('2')&&c.length===2)||available[0];
 chain=get(s.c);s.n=Math.min(Math.max(1,s.n),chain.rows.length);row=chain.rows[s.n-1];
 s.cols=[...new Set(s.cols.filter(c=>available.includes(c)))];
 if(s.cols.length<2){const family=available.filter(c=>route(c)===route(s.c)&&c.length===2);s.cols=family.length>1?family:[s.c,...available.filter(c=>c!==s.c).slice(0,2)]}
}
function side(reveal=false){
 const key=$('search').value.toLowerCase().trim();let group='',markup='';
 for(const t of tasks){
  const name=short[Number(t.id.slice(1))-1];
  if(![t.title,t.id,t.category,name,t.prompt].join(' ').toLowerCase().includes(key))continue;
  if(group!==t.category){group=t.category;markup+=`<div class="cat">${group}</div>`}
  const f=D.full[t.id+'-B2'].rows[0].photo;
  markup+=btn('q',t.id,img(f,'',true)+`<span>${name}</span><small>${t.id}</small>`,'case'+(t.id===s.q?' sel':''),`title="${esc(t.title)}" aria-current="${t.id===s.q}"`)
 }
 $('cases').innerHTML=markup||'<p class="sub" style="padding:10px">未找到题目</p>';
 if(reveal)document.querySelector('.case.sel')?.scrollIntoView({block:'nearest'});
}
function heading(){
 const i=tasks.indexOf(task);
 return `<div class="topic"><span class="id">${s.q}</span><h1>${esc(task.title)}</h1>
 ${btn('prompt','',ic('doc',16)+'题目','link','aria-label="查看原题"')}
 <div class="switcher right">${square('qstep',-1,'left','上一题',i===0)}<i></i>${square('qstep',1,'right','下一题',i===tasks.length-1)}</div></div>`
}
function paint(reveal=false,top=false){
 context();document.title=s.q+' '+short[Number(s.q.slice(1))-1]+' · Code2Real';
 $('modes').innerHTML=Object.entries(modes).map(([k,[icon,label]])=>choice('mode',k,ic(icon)+label,s.mode===k)).join('');
 $('batches').innerHTML=choice('batch','full','全量实验',s.batch==='full')+choice('batch','pilot','预试',s.batch==='pilot');
 if(reveal)side(true);
 $('main').innerHTML=heading()+(s.mode==='flow'?flow():s.mode==='compare'?compare():finals())+'<div class="sub end">Emu 3.5 · 生成影像均为模型合成，展示图片经过压缩。</div>';
 if(top)window.scrollTo(0,0);
 const strip=$('strip'),cur=strip?.querySelector('.sel');
 if(cur)strip.scrollLeft=cur.offsetLeft-strip.offsetLeft-(strip.clientWidth-cur.offsetWidth)/2;
 save()
}
function routeBtns(comp=false){
 return Object.keys(routes).filter(p=>available.some(c=>route(c)===p)).map(p=>choice(comp?'family':'route',p,(p==='base'?'':p+' · ')+routes[p],comp?s.cols.every(c=>route(c)===p):p===route(s.c))).join('')
}
function routeBar(){
 return `<div class="bar"><div class="seg">${routeBtns()}</div>
 <div class="line">${pick('arm',s.c,conditionList().filter(([c])=>route(c)===route(s.c)),'实验条件')}${btn('arms','',ic('grid',16)+'全部组别','plain')}</div></div>`
}
function strip(){
 if(chain.total===1)return '';
 let items='';
 for(let n=1;n<=chain.total;n++){
  const r=chain.rows[n-1];
  if(!r){items+=`<div class="placeholder">第 ${n} 轮<br>未执行</div>`;continue}
  items+=btn('step',n,img(r.photo||r.draft,`${s.c} 第 ${n} 轮${r.failure?'未通过的自画稿':'成片'}`)+`<span class="stamp">第 ${n} 轮</span>`+(r.failure?'<span class="stamp stop">自画稿 · 中止</span>':''),'tile'+(n===s.n?' sel':''),`aria-pressed="${n===s.n}"`)
 }
 return `<div id="strip" style="--n:${chain.total}">${items}</div>`
}

function inputs(r){
 const list=[];
 function add(id,label,file,overlay=''){if(file)list.push({id,label,file,overlay})}
 add('previous','上轮成片',r.previous);
 add('guide',r.n===1?'白底首稿':'补线指导图',r.guide);
 if(r.layer&&r.previous){add('layer','独立线层',r.layer);if(r.photo)add('trace','成片叠线',r.photo,r.layer)}
 add('draft','Emu 自画稿',r.draft);if(r.extracted!==r.layer)add('extracted','提取结果',r.extracted);
 r.refs.forEach((x,i)=>add('ref'+i,'参考图 '+x.id,x.file));return list
}
const result=r=>({id:r.photo?'photo':'draft',label:r.photo?'本轮成片':'未通过的自画稿',file:r.photo||r.draft});
const drawItem=item=>img(item.file,item.label)+(item.overlay?img(item.overlay,'叠加线层',false,'overlay'):'');
function panel(item,slot,caption){
 return `<section class="panel"><div class="phd">${caption}${square('zoom',slot,'expand','放大'+item.label)}</div>
 ${btn('zoom',slot,drawItem(item),'canvas '+item.id,`aria-label="放大${item.label}"`)}</section>`
}
function flow(){
 options=inputs(row);
 if(!row.photo)options=options.filter(x=>x.id!=='draft');
 leftItem=options.find(t=>t.id===s.source)||options[0];rightItem=result(row);
 const label=chain.total===1?'单次生成':`第 ${s.n} 轮`;
 let h=routeBar()+strip()+`<div class="stagebar"><h2>${label}</h2><span class="sep"></span>${btn('refs','',ic('layers',17)+(row.refs.length?'本轮资料':'输入提示词'),'link')}`;
 if(leftItem)h+=`<div class="line"><div class="seg">${choice('layout','pair',ic('columns',16)+'并排',!s.swipe)}${choice('layout','slide',ic('swipe',16)+'滑动对照',s.swipe)}</div></div>`;
 h+='</div>';
 if(row.failure)h+=`<div class="notice">${ic('help')}<span>${esc(row.note||row.failure)}</span></div>`;
 const leftcap=leftItem&&pick('source',leftItem.id,options.map(x=>[x.id,x.label]),'左侧图像');
 const cap=`<b>${rightItem.label} <span class="badge">${s.c}</span></b>`;
 if(!leftItem)h+=`<div style="max-width:950px;margin:auto">${panel(rightItem,'right',cap)}</div>`;
 else if(!s.swipe)h+=`<div class="grid pair">${panel(leftItem,'left',leftcap)}${panel(rightItem,'right',cap)}</div>`;
 else {
  h+=`<div class="bar single"><div class="line">${leftcap}${square('zoom','left','expand','放大左图')}</div><div class="line">${cap}${square('zoom','right','expand','放大右图')}</div></div>
  <div class="slide ${leftItem.id}" style="--pos:50%">${drawItem(rightItem)}${img(leftItem.file,leftItem.label)}
  ${leftItem.overlay?img(leftItem.overlay,'线层',false,'slideoverlay'):''}<span class="stamp">${leftItem.label}</span><span class="stamp after">${rightItem.label}</span>
  <div class="splitline"><span>${ic('handle',21)}</span></div><input id="slider" type="range" value="50" min="0" max="100" aria-label="左右图分界位置"></div>`
 }
 if(row.refs.length)h+=`<div class="summary"><div class="refstrip">${row.refs.map((r,i)=>btn('ref',i,img(r.file,r.id), '',`title="查看参考图 ${r.id}"`)).join('')}</div><p>${esc(row.query||'三张无图注参考图')}</p>${btn('refs','',ic('doc',16)+'图文资料','link')}</div>`;
 if(row.note&&!row.failure)h+=`<p class="sub">${esc(row.note)}</p>`;
 return h
}
function thumb(c,r,draft=false){
 if(!r)return '<div class="placeholder">本组已结束</div>';
 const item=draft?(r.guide||r.draft):r.photo;
 const badge=r.failure?'自画中止 · '+r.failure:draft?(r.n===1?'首稿':'指导图'):'';
 if(!item&&!r.draft)return '<div class="placeholder">本轮无画稿</div>';
 return btn('inspect',c+'/'+r.n+'/'+(draft&&r.guide?'guide':r.photo?'photo':'draft'),img(item||r.draft,c+' R'+r.n,true)+(badge?`<span class="stamp ${r.failure?'stop':''}">${esc(badge)}</span>`:''),'tile')
}
function compare(){
 let text=`<div class="bar"><div class="seg">${routeBtns(true)}</div><div class="seg">${choice('draft',0,'成片',!s.showDraft)}${choice('draft',1,'画稿',s.showDraft)}</div></div>`;
 if(available.length<2)return text+'<p>本题的预试只有一组，可在全量实验中对比更多组别。</p>'+btn('batch','full','查看全量实验','plain');
 const choices=conditionList(),change=s.cols.length>2?'减为两组':'增至三组';
 if(available.length>2)text+=`<div class="line">${btn('ncols','',ic(s.cols.length===2?'plus':'minus',16)+change,'link right')}</div>`;
 text+=`<div class="groupHead" style="--n:${s.cols.length}">${s.cols.map((c,i)=>pick('col'+i,c,choices,'第 '+(i+1)+' 个对照组')).join('')}</div>`;
 const rounds=Math.max(...s.cols.map(c=>get(c).rows.length));
 for(let i=0;i<rounds;i++){
  text+=`<div class="section"><h2>第 ${i+1} 轮</h2></div><div class="grid compare" style="--n:${s.cols.length}">`;
  text+=s.cols.map(c=>thumb(c,get(c).rows[i],s.showDraft)).join('')+'</div>'
 }
 return text
}
function finals(){
 let h=`<div class="sub">本题 ${available.length} 组实验，${available.filter(c=>!get(c).failed).length} 组有终图。点击组名可回看各轮。</div>`;
 for(const p of ['base','B','C','D']){
  const group=available.filter(c=>route(c)===p);if(!group.length)continue;
  h+=`<div class="section"><h2>${p==='base'?'单次基线':p+' · '+routes[p]}</h2></div><div class="grid final">`;
  for(const c of group){
    const r=get(c).rows.at(-1);
    h+=`<div class="entry"><h3>${btn('arm',c,`${c} · ${desc(c)}`,'link')}${square('arm',c,'film','查看逐轮')}</h3>${thumb(c,r)}</div>`
  }
  h+='</div>'
 }
 return h
}
const sheet=$('sheet'),light=$('light'),stage=$('stage');
function openSheet(title,html){
 $('sheetTitle').textContent=title;$('sheetBody').innerHTML=html;
 sheet.showModal();sheet.scrollTop=0
}
function refs(){
 const ext=(url,t)=>/^https?:\/\//.test(url)?`<a target="_blank" rel="noopener noreferrer" href="${esc(url)}">${t}</a>`:'';
 const list=row.refs.map((x,i)=>`<figure>${btn('ref',i,img(x.file,x.id))}<p><b>${x.id}</b>　${esc(x.caption)}</p>${x.regions.map(a=>`<details><summary>${esc(a.name)}</summary>${esc(a.look)}</details>`).join('')}<div class="sub">${esc(x.credit)}　${ext(x.url,'出处')}　${ext(x.license,'许可')}</div></figure>`).join('');
 openSheet(`${s.q} · ${s.c} · 第 ${s.n} 轮`,`<h3>初始提示词</h3><p>${esc(task.prompt)}</p>${row.query?'<h3>检索词</h3>'+esc(row.query):''}${list?'<h3>参考图</h3>'+list:''}${row.texts.length?'<h3>文字资料</h3>':''}${row.texts.map(t=>`<p><b>${esc(t.id)}</b>　${esc(t.text)}</p>`).join('')}`)
}
function switchArm(c){s.c=c;s.mode='flow';s.cols=[];s.source='guide';sheet.close();paint(false,true)}
function doAct(a,v){
 switch(a){
 case 'menu':document.body.classList.toggle('opened');return;
 case 'qstep':{const t=tasks[tasks.indexOf(task)+Number(v)];if(t)doAct('q',t.id);return}
 case 'q':case 'batch':if(a==='q')s.q=v;else s.batch=v;
  document.body.classList.remove('opened');$('search').value='';paint(true,true);return;
 case 'mode':s.mode=v;paint(false,true);return;
 case 'arm':switchArm(v);return;
 case 'route':case 'family':{
  const cs=available.filter(c=>route(c)===v);
  if(a==='route')return switchArm(cs.find(c=>c.slice(1)===s.c.slice(1))||cs.find(c=>c.length===2&&c.endsWith('2'))||cs[0]);
  s.cols=cs.slice(0,3);break
 }
 case 'step':s.n=+v;break;
 case 'source':s.source=v;break;
 case 'layout':s.swipe=v==='slide';break;
 case 'draft':s.showDraft=!!Number(v);break;
 case 'ncols':s.cols.length>2?s.cols.pop():s.cols.push(available.find(c=>!s.cols.includes(c)));break;
 case 'refs':return refs();
 case 'prompt':return openSheet(task.title,`<h3>${s.q} · ${esc(task.category)}</h3><p>${esc(task.prompt)}</p>`);
 case 'arms':return openSheet('选择实验组',Object.entries(routes).map(([key,title])=>{
  const cs=available.filter(c=>route(c)===key);
  return cs.length?'<h3>'+title+'</h3>'+cs.map(c=>btn('arm',c,c+' · '+desc(c)+(get(c).failed?'　中止':''),'plain'+(s.c===c?' sel':''))).join(''):''
 }).join(''));
 case 'help':document.body.classList.remove('opened');return openSheet('浏览说明','<h3>逐轮浏览</h3>点选上方的成片，切换下方左图，可对比上轮照片、白底首稿、线层、指导图或参考图。滑动分隔线查看细节。<h3>大图查看</h3>单击大图或滚轮缩放，拖动平移。切换图片保留缩放位置。左右方向键切图，Esc 返回。<h3>实验组</h3>B 从整体深入细节，C 从主体向周围纠偏，D 从关键局部展开。0 不画稿，1 只画首稿，2 逐轮补线。E 表示 Emu 自画。自画提取失败时只展示该轮画稿。<h3>批次</h3>全量实验和预试分开展示。所有成片均由模型合成。');
 case 'close':sheet.close();return;
 case 'ref':return openPhotos(row.refs.map((x,i)=>({file:x.file,label:x.id,id:'ref'+i,caption:'参考图 '+x.id})),+v);
 case 'zoom':{
   const photos=[...chain.rows.map(r=>({...result(r),label:'第 '+r.n+' 轮',caption:s.c+' · 第 '+r.n+' 轮'+(r.photo?' 成片':' 自画稿')}))];
   if(leftItem)photos.splice(s.n-1,0,{...leftItem,caption:s.c+' · 第 '+s.n+' 轮 '+leftItem.label});
   return openPhotos(photos,s.n-1+Number(v==='right'&&!!leftItem))
 }
 case 'inspect':{
   const [c,n,id]=v.split('/');const list=[];
   const keys=s.mode==='compare'?s.cols:[c];
   for(const key of keys)for(const r of get(key).rows){
    if(s.mode==='compare'&&r.n!==+n)continue;
    const item=(id==='guide'&&r.guide)?{file:r.guide,id:'guide'}:result(r);
    list.push({...item,key,n:r.n,label:s.mode==='compare'?key:'第 '+r.n+' 轮',caption:key+' · 第 '+r.n+' 轮'+(item.id==='guide'?' 指导图':r.photo?' 成片':' 自画稿')})
   }
   return openPhotos(list,list.findIndex(x=>x.n===+n&&x.key===c))
 }
 case 'exit':light.close();return;
 case 'goto':showPhoto(+v);return;
 case 'scale':scaleTo(+v===0?1:z*Number(v));return;
 case 'viewRound':{const it=lightList[li];light.close();s.n=it.n;switchArm(it.key);return}
 default:if(a.startsWith('col')){const n=+a[3],j=s.cols.indexOf(v);if(j!==-1)s.cols[j]=s.cols[n];s.cols[n]=v}else return
 }
 paint()
}

let z=1,tx=0,ty=0,drag=null;
function openPhotos(list,n){
 lightList=list;z=1;tx=ty=0;light.showModal();showPhoto(n)
}
function showPhoto(n){
 if(!lightList[n])return;li=n;
 const item=lightList[li];
 $('lightbar').innerHTML=`<b>${s.q}　${esc(item.caption)}</b><div class="right"></div>
 ${square('scale',0.666667,'minus','缩小')}${btn('scale',0,'100%','','id="zoomval" title="重置缩放"')}${square('scale',1.5,'plus','放大')}
 <a class="square" href="${ROOT+item.file}" download="${s.q}-${esc(item.caption)}.${item.file.split('.').pop()}" title="保存图片" aria-label="保存图片">${ic('save')}</a>
 ${square('exit','','close','关闭大图')}`;
 stage.innerHTML=`<div class="big ${item.id}">${drawItem(item)}</div>`;
 $('lightfoot').innerHTML=square('goto',li-1,'left','上一张',li===0)+lightList.map((o,i)=>choice('goto',i,o.label,i===li)).join('')+square('goto',li+1,'right','下一张',li===lightList.length-1)+(item.key?btn('viewRound','','逐轮浏览'):'');
 scaleTo(z);$('lightfoot').querySelector('.sel')?.scrollIntoView({block:'nearest',inline:'nearest'})
}
function scaleTo(next,dx=0,dy=0){
 const n=Math.max(1,Math.min(12,next)),lim=(size,value)=>Math.sign(value)*Math.min(size*(n-1)/2,Math.abs(value));
 tx=lim(stage.clientWidth,dx+(tx-dx)*n/z);ty=lim(stage.clientHeight,dy+(ty-dy)*n/z);z=n;
 stage.firstElementChild.style.transform=`translate(${tx}px,${ty}px) scale(${z})`;
 stage.style.cursor=z>1?'grab':'zoom-in';$('zoomval').textContent=Math.round(z*100)+'%'
}
function zoomAt(e,f){const b=stage.getBoundingClientRect();scaleTo(f,e.clientX-b.left-b.width/2,e.clientY-b.top-b.height/2)}
stage.onwheel=e=>{e.preventDefault();zoomAt(e,z*(e.deltaY<0?1.2:1/1.2))};
stage.onpointerdown=e=>{stage.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,tx,ty}};
stage.onpointermove=e=>{if(drag&&z>1){tx=drag.tx+e.clientX-drag.x;ty=drag.ty+e.clientY-drag.y;scaleTo(z)}};
stage.onpointerup=e=>{if(!drag)return;let dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag=null;if(Math.hypot(dx,dy)<6)zoomAt(e,z>1?1:2.5);else if(z===1&&Math.abs(dx)>55)showPhoto(li+(dx<0?1:-1))};
stage.onpointercancel=()=>drag=null;
document.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(b)doAct(b.dataset.act,b.dataset.v)});
document.addEventListener('change',e=>{if(e.target.dataset.select)doAct(e.target.dataset.select,e.target.value)});
document.addEventListener('input',e=>{if(e.target.id==='slider')e.target.parentElement.style.setProperty('--pos',e.target.value+'%')});
$('search').oninput=()=>side();$('shade').onclick=()=>document.body.classList.remove('opened');
sheet.onclick=e=>{if(e.target===sheet&&e.clientX<sheet.getBoundingClientRect().left)sheet.close()};
document.addEventListener('keydown',e=>{
 if(light.open){if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();showPhoto(li+(e.key==='ArrowRight'?1:-1))}if(['+','=','-','0'].includes(e.key))scaleTo(e.key==='0'?1:z*(e.key==='-'?.75:1.4));return}
 if(sheet.open)return;
 if(e.key==='Escape')document.body.classList.remove('opened');
 if(e.target.matches('select,input')){if(e.target.id==='search'&&e.key==='Enter')document.querySelector('.case')?.click();return}
 if(e.key==='/'&&!e.ctrlKey){e.preventDefault();if(innerWidth<=980)document.body.classList.add('opened');$('search').focus();return}
 if(s.mode==='flow'&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();doAct('step',s.n+(e.key==='ArrowRight'?1:-1))}
});
document.addEventListener('load',e=>{
 const m=e.target;if(m.tagName!=='IMG')return;
 if(m.closest('#strip')&&m.naturalHeight>m.naturalWidth)$('strip').classList.add('portrait');
 if(m.closest('.slide')&&m===m.parentElement.firstElementChild)m.parentElement.style.setProperty('--width',(m.naturalWidth/m.naturalHeight*70)+'vh')
},true);
window.onhashchange=loadHash;
if(D)loadHash();else $('main').textContent='没有读取到图片索引。请解压完整文件夹后打开 index.html。'

