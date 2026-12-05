// Shared visual constants and value formatters for every chart.
const PINK=0xEC4899, INK=0x17121A, MUTED=0x64748B;
const PALETTE=[0xEC4899,0x94A3B8,0xCBD5E1,0xF472B6,0x64748B,0xE2E8F0,0xBE185D,0x475569,0xFDA4AF,0x334155];
const $=id=>document.getElementById(id);
const money=n=>'$'+Number(n||0).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const num=n=>Number(n||0).toLocaleString('en-US');
let roots=[];

// The detail strip is shared by chart hover and selection interactions.
function detail(title,body,apply){
  $('detail').querySelector('b').textContent=title;
  $('detail').querySelector(':scope > span:nth-of-type(2)').textContent=body;
  const result=$('detail').querySelector('.detailresult');
  result.innerHTML=apply?'<button class="apply">Apply as filter</button>':'';
  if(apply)result.querySelector('button').onclick=apply;
}
// Populate filter options from the Flask API rather than local arrays.
async function options(){
  const data=await fetch('/api/options').then(r=>r.json());
  for(const [id,list] of [['branch',data.branches],['product',data.products],['category',data.categories],['brand',data.brands],['employee',data.employees]]){
    for(const item of list){const option=document.createElement('option');
      option.value=item.id??item.name;
      option.textContent=item.name;
      $(id).append(option)}
  }
}
function filters(){return new URLSearchParams(Object.fromEntries(['year','branch','product','category','brand','employee','start','end','metric'].map(id=>[id,$(id).value]).filter(x=>x[1])))}
function chartRoot(id){const r=am5.Root.new(id);
  r.setThemes([am5themes_Animated.new(r)]);
  roots.push(r);
  return r}
function setKpis(k){
  const items=[['Total revenue',money(k.revenue),'Selected period'],['Total profit',money(k.profit),k.revenue?`${(k.profit/k.revenue*100).toFixed(1)}% margin`:'' ],['Operating expenses',money(k.expenses),'Branch operating costs'],['Transactions',num(k.transactions),'Completed sales'],['Products sold',num(k.units),'Units across selected sales'],['Active branches',num(k.active_branches),'With sales in period'],['Top product',k.best_product?.[0]?.name||'—','By units sold'],['Avg. transaction',money(k.avg_transaction),'Revenue per transaction']];
  $('kpis').innerHTML=items.map(x=>`<div class="kpi"><div class="kt">${x[0]}</div><div class="kv" title="${x[1]}">${x[1]}</div><div class="ks">${x[2]}</div></div>`).join('');
}
// Plot the selected sales metric across the reporting months.
function lineChart(data){
  const r=chartRoot('linechart'),chart=r.container.children.push(am5xy.XYChart.new(r,{paddingLeft:4,paddingRight:8}));
  const x=chart.xAxes.push(am5xy.CategoryAxis.new(r,{categoryField:'month',renderer:am5xy.AxisRendererX.new(r,{minGridDistance:24})}));
  x.get('renderer').labels.template.setAll({fill:am5.color(MUTED),fontSize:10});
  x.data.setAll(data);
  const metric=$('metric').value, quantity=metric==='quantity';
  const y=chart.yAxes.push(am5xy.ValueAxis.new(r,{renderer:am5xy.AxisRendererY.new(r,{minGridDistance:28}),numberFormat:quantity?'#,###':'$#.0a'}));
  y.get('renderer').labels.template.setAll({fill:am5.color(MUTED),fontSize:9});
  const series=chart.series.push(am5xy.LineSeries.new(r,{xAxis:x,yAxis:y,categoryXField:'month',valueYField:'value',tooltip:am5.Tooltip.new(r,{labelText:`{categoryX}: {valueY.formatNumber('${quantity?'#,###':'#,###.00'}')}`}),stroke:am5.color(PINK),fill:am5.color(PINK)}));
  series.strokes.template.setAll({strokeWidth:2});
  series.fills.template.setAll({visible:true,fillOpacity:.12});
  series.bullets.push(()=>am5.Bullet.new(r,{sprite:am5.Circle.new(r,{radius:3.5,fill:am5.color(PINK),stroke:am5.color(INK),strokeWidth:1,interactive:true})}));
  series.data.setAll(data);
  series.dataItems.forEach(item=>item.get('bullet')?.get('sprite').events.on('click',()=>{const v=item.dataContext;
    detail(`${v.month} · ${$('year').value}`,`Selected ${$('metric').selectedOptions[0].text.toLowerCase()}: ${quantity?num(v.value):money(v.value)}.`,null)}));
  $('trendlabel').textContent=$('metric').selectedOptions[0].text;
  chart.set('cursor',am5xy.XYCursor.new(r,{behavior:'none',xAxis:x}));
  chart.appear(350,40);
}
// Build vertical comparison columns with hover values and click-to-filter behavior.
function barChart(id,data,field,filterKey){
  const r=chartRoot(id),chart=r.container.children.push(am5xy.XYChart.new(r,{paddingLeft:4,paddingRight:8,paddingBottom:15}));
  const units=field==='units', product=id==='productchart';
  const plotData=data.map(d=>{const words=d.name.split(' '),mid=Math.ceil(words.length/2);
    return {...d,chartName:product?words.slice(0,mid).join(' ')+'\n'+words.slice(mid).join(' '):d.city||d.name.replace('Glow Skin ','')}});
  const x=chart.xAxes.push(am5xy.CategoryAxis.new(r,{categoryField:'chartName',renderer:am5xy.AxisRendererX.new(r,{minGridDistance:product?48:32,cellStartLocation:.12,cellEndLocation:.88})}));
  x.get('renderer').labels.template.setAll({fill:am5.color(MUTED),fontSize:product?8:9,oversizedBehavior:'wrap',maxWidth:product?92:76,textAlign:'center'});
  x.data.setAll(plotData);
  const y=chart.yAxes.push(am5xy.ValueAxis.new(r,{renderer:am5xy.AxisRendererY.new(r,{minGridDistance:26}),numberFormat:units?'#,###':'$#.0a',min:0}));
  y.get('renderer').labels.template.setAll({fill:am5.color(MUTED),fontSize:9});
  const tip=units?'{name}\n{valueY} units':`{name}\n${field==='profit'?'Profit':'Revenue'}: \${valueY.formatNumber('#,###.00')}`;
  const tooltip=am5.Tooltip.new(r,{labelText:tip,pointerOrientation:'horizontal'});
  tooltip.get('background').setAll({fill:am5.color(INK),stroke:am5.color(PINK),fillOpacity:1,strokeWidth:1});
  tooltip.label.setAll({fill:am5.color(0xFFFFFF),fontSize:12,fontWeight:'600'});
  const series=chart.series.push(am5xy.ColumnSeries.new(r,{xAxis:x,yAxis:y,categoryXField:'chartName',valueYField:field,tooltip,sequencedInterpolation:true}));
  series.columns.template.setAll({fill:am5.color(PINK),strokeOpacity:0,cornerRadiusTL:4,cornerRadiusTR:4,interactive:true,tooltipText:tip,tooltipPosition:'pointer'});
  series.columns.template.states.create('hover',{fill:am5.color(0xDB2777)});
  let selectedBar=null;
  series.columns.template.events.on('pointerover',event=>{const item=event.target.dataItem?.dataContext;
    if(item)detail(item.name,units?`${num(item[field])} units sold`:`${field==='profit'?'Profit':'Revenue'} ${money(item[field])}`,null)});
  series.columns.template.events.on('click',event=>{const item=event.target.dataItem?.dataContext;
    if(!item)return;
    if(selectedBar)selectedBar.set('fill',am5.color(PINK));
    selectedBar=event.target;
    selectedBar.set('fill',am5.color(0xBE185D));
    detail(item.name,`${units?num(item[field])+' units':money(item[field])} · Apply to filter the dashboard.`,()=>{if(filterKey==='branch')$('branch').value=item.id;
      if(filterKey==='product')$('product').value=item.id;
      refresh()})});
  series.data.setAll(plotData);
  chart.appear(350,40);
}
// Display the selected metric's category share in a donut and readable list.
function pieChart(data,field,label){
  const r=chartRoot('donutchart'),chart=r.container.children.push(am5percent.PieChart.new(r,{innerRadius:am5.percent(62)}));
  const valueTip=field==='units'?"{category}: {value.formatNumber('#,###')} units ({valuePercentTotal.formatNumber('0.0')}%)":`{category}: \${value.formatNumber('#,###.00')} ({valuePercentTotal.formatNumber('0.0')}%)`;
  const series=chart.series.push(am5percent.PieSeries.new(r,{valueField:field,categoryField:'name',alignLabels:false,tooltip:am5.Tooltip.new(r,{labelText:valueTip})}));
  series.labels.template.setAll({forceHidden:true});
  series.ticks.template.setAll({forceHidden:true});
  series.slices.template.setAll({stroke:am5.color(0xFFFFFF),strokeWidth:2,templateField:'sliceSettings'});
  const colors=data.map((_,i)=>PALETTE[i%PALETTE.length]);
  const total=data.reduce((sum,item)=>sum+item[field],0);
  series.slices.template.events.on('click',event=>{const item=event.target.dataItem?.dataContext;
    if(item)detail(item.name,`${field==='units'?num(item[field])+' units':money(item[field])+' '+label.toLowerCase()} · Apply to filter.`,()=>{$('category').value=item.name;
      refresh()})});
  series.data.setAll(data.map((d,i)=>({...d,sliceSettings:{fill:am5.color(colors[i])}})));
  $('categorylegend').replaceChildren(...data.map((item,i)=>{const share=total?item[field]/total*100:0,amount=field==='units'?`${num(item[field])} units`:money(item[field]);
    const button=document.createElement('button');
    button.className='category-choice';
    button.title=`${item.name}: ${amount} (${share.toFixed(1)}%)`;
    button.innerHTML=`<i style="background:#${colors[i].toString(16).padStart(6,'0')}"></i><span>${item.name}</span><b>${share.toFixed(1)}%</b>`;
    button.onclick=()=>detail(item.name,`${amount} · Apply to filter.`,()=>{$('category').value=item.name;
      refresh()});
    return button}));
  chart.appear(350,40);
}
// Show products with the smallest available-stock to minimum-stock ratios.
function stockList(rows){
  $('stocklist').innerHTML=rows.length?rows.map(x=>{const pct=Math.max(5,Math.min(100,x.stock/x.minimum*100));
    return `<div class="stock" title="${x.name} · ${x.stock} on hand · minimum ${x.minimum}"><span class="sname">${x.name}</span><span class="count">${x.stock} / ${x.minimum}</span><div class="track"><div class="fill" style="width:${pct}%;opacity:${x.stock<x.minimum?1:.55}"></div></div></div>`}).join(''):'<div class="empty">No stock data for these filters</div>';
}
// Refresh KPIs and all sales charts after any filter or metric change.
async function refresh(){
  const data=await fetch('/api/dashboard?'+filters()).then(r=>r.json());
  setKpis(data.kpis);
  roots.forEach(r=>r.dispose());
  roots=[];
  const key=$('metric').value,measure={revenue:{field:'revenue',label:'Revenue'},quantity:{field:'units',label:'Quantity sold'},profit:{field:'profit',label:'Profit'}}[key];
  $('branchmeasure').textContent=`${measure.label} by location · hover for value`;
  $('productheading').textContent=`Top 5 products by ${measure.label.toLowerCase()}`;
  $('productmeasure').textContent=`${measure.label} · hover for value`;
  $('categoryheading').textContent=key==='revenue'?'Revenue mix':`${measure.label} mix`;
  $('categorysubheading').textContent=`Category share by ${measure.label.toLowerCase()}`;
  if(data.monthly.length)lineChart(data.monthly);
  else $('linechart').innerHTML='<div class="empty">No sales in this period</div>';
  if(data.categories.length)pieChart(data.categories,measure.field,measure.label);
  else $('categorylegend').innerHTML='<div class="empty">No data</div>';
  if(data.branches.length)barChart('barchart',data.branches,measure.field,'branch');
  else $('barchart').innerHTML='<div class="empty">No data</div>';
  if(data.products.length)barChart('productchart',data.products.slice(0,5),measure.field,'product');
  else $('productchart').innerHTML='<div class="empty">No data</div>';
  stockList(data.inventory);
}
async function init(){
  await options();
  $('reset').onclick=()=>{for(const id of ['year','branch','product','category','brand','employee','start','end','metric'])$(id).value=id==='year'?'2026':id==='metric'?'revenue':'';
    refresh()};
  for(const id of ['year','branch','product','category','brand','employee','start','end','metric'])$(id).addEventListener('change',refresh);
  await refresh();
}
init().catch(error=>{console.error(error);
  detail('Could not load dashboard','Start the app from start.bat so its API and database are available.')});
