(function(){
var IMG=window.IMG||{};
document.querySelectorAll('img[data-img]').forEach(function(im){var k=im.getAttribute('data-img');if(IMG[k])im.src=IMG[k];});
var $=function(id){return document.getElementById(id);};
var J=window.JOBS||[],DAY=864e5;
var DIRS=['游戏交互/UI','HMI/座舱 UX','动效','3D/技术美术','产品/体验设计'];
var SEN=['实习','初级','中级','资深','专家/主管','总监/负责人'];
function region(l){if(/China|上海|北京|广州|深圳|杭州|成都/.test(l))return '中国';if(/Multiple/.test(l))return '多地';if(/United States|USA|Canada|California|Pennsylvania|Carolina|CA -|US -/.test(l))return '北美';if(/Spain|UK|Germany|France|Ireland/.test(l))return '欧洲';if(/Japan|Australia|Malaysia|Singapore|Korea/.test(l))return '亚太';if(/Brazil|Mexico/.test(l))return '拉美';return '其他';}
function today(){var d=new Date();return Date.UTC(d.getFullYear(),d.getMonth(),d.getDate());}
function dnum(s){var p=s.split('-');return Date.UTC(+p[0],+p[1]-1,+p[2]);}
var T=today();
J.forEach(function(j){j.region=region(j.location);j.age=Math.round((T-dnum(j.updated))/DAY);
 j.st=j.age>60?'下架':j.age>30?'待复核':j.age<=7?'新':'有效';});
var STC={'新':'s-new','有效':'s-ok','待复核':'s-chk','下架':'s-off'};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
DIRS.forEach(function(d){var l=document.createElement('label');l.className='chip';l.innerHTML='<input type="checkbox" value="'+d+'" checked><span>'+d+'</span>';$('fDir').appendChild(l);});
function opts(sel,list){sel.innerHTML='<option value="all">全部</option>'+list.map(function(x){return '<option>'+x+'</option>';}).join('');}
opts($('fCity'),['中国','北美','欧洲','亚太','拉美','多地','其他'].filter(function(r){return J.some(function(j){return j.region===r;});}));
opts($('fSen'),SEN.filter(function(s){return J.some(function(j){return j.seniority===s;});}));
var snapAge=window.SNAP?Math.round((T-dnum(window.SNAP.slice(0,10)))/DAY):0;
if(snapAge>=2){$('stale').hidden=false;$('stale').textContent='注意：这份快照抓取于 '+window.SNAP+'（上海时间），已过去 '+snapAge+' 天。岗位可能已经关闭，请点开来源核对；状态按今天重新计算。';}
var cur=[];
function filt(){var dirs=[].map.call(document.querySelectorAll('#fDir input:checked'),function(i){return i.value;});
 var c=$('fCity').value,s=$('fSen').value,a=+$('fAge').value,cr=$('fCred').value,q=$('fQ').value.trim().toLowerCase(),ex=$('fEx').checked,off=$('fOff').checked;
 var out=J.filter(function(j){if(dirs.indexOf(j.category)<0)return false;if(c!=='all'&&j.region!==c)return false;if(s!=='all'&&j.seniority!==s)return false;
  if(j.age>a)return false;if(cr!=='all'&&j.credibility!==cr)return false;if(!ex&&j.sample)return false;if(!off&&j.st==='下架')return false;
  if(q&&(j.company+' '+j.title).toLowerCase().indexOf(q)<0)return false;return true;});
 if($('fGrp').checked){var seen={},res=[];out.forEach(function(j){var k=j.group||j.id;if(seen[k]){seen[k].n++;seen[k].locs.push(j.location);return;}var o=Object.assign({},j,{n:1,locs:[j.location]});seen[k]=o;res.push(o);});out=res;}
 else out=out.map(function(j){return Object.assign({},j,{n:1,locs:[j.location]});});
 out.sort(function(x,y){return (x.sample-y.sample)||(x.age-y.age)||x.company.localeCompare(y.company);});return out;}
function render(){cur=filt();var real=cur.filter(function(j){return !j.sample;});
 var u=$('fGrp').checked?'组':'条';var m=[[cur.length,u+'（当前筛选）'],[real.length,u+'真实岗位'],[real.filter(function(j){return j.st==='新';}).length,u+' 7 天内更新'],[real.filter(function(j){return j.st==='待复核'||j.st==='下架';}).length,u+'需复核或已下架'],[cur.length-real.length,u+'示例数据']];
 $('meters').innerHTML=m.map(function(x){return '<div class="meter"><b>'+x[0]+'</b><span>'+x[1]+'</span></div>';}).join('');
 $('jobB').innerHTML=cur.length?cur.map(function(j){var loc=j.n>1?esc(j.locs[0])+' <span class="grpn">等 '+j.n+' 地</span>':esc(j.location);
  var t=j.sample?'<span class="exb">示例</span> '+esc(j.title.replace(/^【示例】/,'')):'<a href="'+esc(j.url)+'" target="_blank" rel="noopener">'+esc(j.title)+'</a>';
  return '<tr class="'+(j.sample?'ex':'')+'"><td><span class="tag '+STC[j.st]+'">'+j.st+'</span></td><td>'+esc(j.company)+'</td><td class="t">'+t+'</td><td>'+esc(j.category)+'</td><td>'+esc(j.seniority)+'</td><td>'+loc+'</td><td class="mono">'+esc(j.updated)+'<br><span class="small">'+(j.age<=0?'今天':j.age+' 天前')+'</span></td><td class="mono small">'+esc(j.last_verified)+'</td><td class="small">'+esc(j.sample?'示例数据（非真实岗位）':'A 官方 · Greenhouse')+'</td><td class="small">'+esc(j.referral||'无')+'</td></tr>';}).join(''):'<tr><td colspan="10">没有符合条件的岗位。试试放宽地区或更新时间。</td></tr>';}
['fCity','fSen','fAge','fCred','fEx','fGrp','fOff'].forEach(function(id){$(id).addEventListener('change',render);});
$('fQ').addEventListener('input',render);$('fDir').addEventListener('change',render);
function dl(name,text,type){var b=new Blob([text],{type:type});var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},500);}
function csvq(v){v=String(v==null?'':v);return /[",\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;}
$('csv').onclick=function(){var h=['状态','公司','岗位','方向','资深度','地点','合并地点数','首发','更新','来源链接','来源','可信度','抓取时间','最后核验','内推','是否示例'];
 var rows=cur.map(function(j){return [j.st,j.company,j.title,j.category,j.seniority,j.locs.join(' / '),j.n,j.first_published,j.updated,j.url,j.source,j.credibility,j.fetched_at,j.last_verified,j.referral||'无',j.sample?'是':'否'];});
 dl('game-hmi-jobs-'+new Date().toISOString().slice(0,10)+'.csv','\ufeff'+[h].concat(rows).map(function(r){return r.map(csvq).join(',');}).join('\n'),'text/csv;charset=utf-8');};
$('brief').onclick=function(){var real=cur.filter(function(j){return !j.sample&&j.st!=='下架';});var d=new Date();
 var ds=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
 var L=['【游戏交互 / HMI 设计岗位日报 · '+ds+'】（草稿，发布前逐条核对）','','今日筛选：'+real.length+' 组岗位（已合并同岗多地），其中 7 天内更新 '+real.filter(function(j){return j.st==='新';}).length+' 组；待复核 '+real.filter(function(j){return j.st==='待复核';}).length+' 组。',''];
 DIRS.forEach(function(dr){var xs=real.filter(function(j){return j.category===dr;});if(!xs.length)return;L.push('■ '+dr+'（'+xs.length+'）');
  xs.slice(0,8).forEach(function(j){L.push('· '+j.company+'｜'+j.title+'｜'+j.locs[0]+(j.n>1?' 等 '+j.n+' 地':'')+'｜更新 '+j.updated+(j.st==='待复核'?'｜待复核':''));L.push('  来源：'+j.url);});
  if(xs.length>8)L.push('  …另有 '+(xs.length-8)+' 组，见完整表');L.push('');});
 L.push('说明：以上岗位均来自企业官方公开招聘页，抓取于 '+(window.SNAP||'')+'（上海时间），请以来源页为准。本表不提供内推承诺，不收集任何个人信息。');
 $('briefOut').hidden=false;$('briefOut').textContent=L.join('\n');$('copy').hidden=false;};
$('copy').onclick=function(){var t=$('briefOut').textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){$('copy').textContent='已复制';},function(){dl('daily-brief.txt',t,'text/plain;charset=utf-8');});};
render();
var PATHS={n:['in','parse','gen','val','gate','out'],t:['in','parse','gen','local','val','gate','out'],r:['in','parse','gen','val','gate','regen','val','gate','out']};
var NOTE={n:'正常执行：来源清单先过 robots 审计 → 按每源 1 秒间隔抓取官方接口快照 → 远程模型把岗位标题归到五个方向 → 去重并判断过期 → 人只核对新增和状态变化 → 发布日更表和简报草稿。',
 t:'模型超时：归类请求失败时改用本地关键词规则（build_dataset.py 的正则，本站现有数据就是这样归类的），标记「待人工确认方向」，流程不中断。',
 r:'人工退回：核对时发现归类错误或岗位已关闭，只把这一条退回重核（重新抓来源、重新归类），其余条目照常发布；同一条退回 2 次就人工处理（退回机制参照方向 06 的 LangGraph interrupt 实测，本方向为设计，未单独实测）。'};
var svg=document.querySelector('.branch-svg'),bc='n',timer=null;
function lit(b,upto){var p=PATHS[b],n=upto==null?p.length:upto;
 svg.querySelectorAll('.e').forEach(function(e){e.setAttribute('class',e.getAttribute('class').replace(/ lit-\w/g,''));});
 svg.querySelectorAll('.nd').forEach(function(g){g.setAttribute('class','nd');});
 for(var i=0;i<n;i++){var g=svg.querySelector('.nd[data-n="'+p[i]+'"]');if(g)g.setAttribute('class','nd lit'+((p[i]==='local'||p[i]==='regen')?' warn':'')+(i===n-1&&upto!=null?' cur':''));
  if(i>0){var e=svg.querySelector('.e[data-a="'+p[i-1]+'"][data-b="'+p[i]+'"]');if(e)e.setAttribute('class',e.getAttribute('class')+' lit-'+b);}}
 $('branchNote').textContent=NOTE[b];}
document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(btn){btn.onclick=function(){clearInterval(timer);bc=btn.getAttribute('data-b');document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(x){x.className=x===btn?'on':'';});lit(bc);};});
$('stepBtn').onclick=function(){clearInterval(timer);var k=1;lit(bc,k);timer=setInterval(function(){k++;if(k>PATHS[bc].length){clearInterval(timer);lit(bc);return;}lit(bc,k);},700);};
lit('n');
})();
