/* Shared ranking for the price page options: one entry per shop, compared in MOP per normal size. */
var LR=(function(){
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function cur(c){return c==='MOP'?'MOP$':c==='HKD'?'HK$':c+' '}
function md(d){var p=d.split('-');return (+p[1])+'月'+(+p[2])+'日'}
function build(db){
  var fx=(db.fx&&db.fx.HKD)||1.03;
  var rounds=db.rounds.map(function(r){return r.date}).sort(),last=rounds[rounds.length-1];
  var out=db.products.map(function(p){
    var n=p.norm||{unit:p.id,factor:1,short:p.name,size:''};
    var mine=rounds.filter(function(d){return db.records.some(function(r){return r.product===p.id&&r.round===d})});
    var pl=mine[mine.length-1]||last,pv=mine.length>1?mine[mine.length-2]:null;
    var now=db.records.filter(function(r){return r.product===p.id&&r.round===pl&&r.per_unit!=null});
    function row(r){var m=r.per_unit*(r.currency==='HKD'?fx:1);
      var tot=r.landed_total!=null?r.landed_total:r.price;
      return {shop:r.merchant.split('（')[0],full:r.merchant,norm:m*n.factor,unit:m,per:r.per,
        pack:cur(r.currency)+(+tot).toFixed(tot%1?1:0)+(r.currency!=='MOP'?'（約MOP$'+(tot*fx).toFixed(0)+'）':''),
        buy:r.buy||'',kind:r.kind||(r.status==='verified'?'送貨上門':r.status==='reference'?'門市參考':'香港參考'),
        st:r.status,rec:r,note:r.note||''};}
    function best(list){var m={};list.forEach(function(x){if(!m[x.shop]||x.norm<m[x.shop].norm)m[x.shop]=x});
      return Object.keys(m).map(function(k){return m[k]}).sort(function(a,b){return a.norm-b.norm})}
    var rank=best(now.filter(function(r){return r.status==='verified'||r.status==='reference'}).map(row));
    var hk=best(now.filter(function(r){return r.status==='hk_ref'}).map(row));
    return {p:p,n:n,rank:rank,hk:hk,last:pl,prev:pv};
  });
  return {list:out,last:last,fx:fx,rounds:rounds.length};
}
function img(it,cls,base){return it.p.img?'<img class="'+(cls||'pic')+'" src="'+(base||'../img/')+esc(it.p.img)+'" alt="'+esc(it.n.short)+'" loading="lazy">':''}
function pct(a,b){var p=(b.norm-a.norm)/a.norm*100;if(Math.abs(b.norm-a.norm)<0.005)return 0;return p<1?p.toFixed(1):Math.round(p)}
function money(x){return 'MOP$'+x.toFixed(x<100?1:0)}
function rest(item,from){var s='';item.rank.slice(from).forEach(function(x,i){s+='<div class="r"><b>'+(from+i+1)+'. '+esc(x.shop)+'</b> '+money(x.norm)+'/'+item.n.unit+' <span class="k">'+x.kind+'</span><br><span class="m">'+esc(x.buy)+' · '+x.pack+'</span></div>'});
  if(item.hk.length){s+='<div class="h">香港參考（唔送澳門或者唔同版本）</div>';item.hk.forEach(function(x){s+='<div class="r"><b>'+esc(x.full)+'</b> '+money(x.norm)+'/'+item.n.unit+'<br><span class="m">'+esc(x.buy)+' · '+x.pack+'</span></div>'})}
  if(item.p.img_src)s+='<div class="h">商品圖：'+esc(item.p.img_src)+'（只作認貨用）</div>';
  return s}
function load(cb,path){fetch(path||'../db.json',{cache:'no-store'}).then(function(r){return r.json()}).then(function(db){cb(build(db),db)}).catch(function(){var m=document.getElementById('meta');if(m)m.textContent='載入唔到資料，請重新整理'})}
return {cur:cur,img:img,esc:esc,md:md,pct:pct,money:money,rest:rest,load:load};
})();
