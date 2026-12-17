"""按实际完成的三组原图生成本地滑动对照页。"""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import cinema as c,json
from pathlib import Path
def build():
 rows=[]
 for k,o in c.cams.items():
  paths=[c.r.refs(k)]+[c.base/t/(t+k+'_0000.png') for t in ('Cinema','Lumen')]
  if not paths[0].exists() or not any(p.exists() for p in paths[1:]):continue
  rows.append([k,'',o['name'],o['w'],o['h'],*[p.relative_to(c.r.root).as_posix() if p.exists() else None for p in paths]])
 if not rows:return
 s=(c.r.here.parent/'Album.template').read_text(encoding='utf8')
 s=s.replace('__ROWS__',json.dumps(rows,ensure_ascii=False)).replace("k+'  '+cn+' · '+en","en")
 s=s[:s.index('<nav>')]+'''<nav><select id=a aria-label="左侧画面"></select><select id=b aria-label="右侧画面"></select></nav>
<style>nav{display:grid;grid-template-columns:repeat(2,minmax(0,200px));gap:14px;flex-wrap:nowrap;padding:10px 12px}nav select{width:100%;min-width:0;max-width:none;text-align:center}#msg{position:absolute;top:55px;left:10px}#msg:empty{display:none}@media(max-width:580px){nav select{font-size:12px;padding:6px 2px}h1,#res{display:none}header{gap:5px}#pick{max-width:calc(100vw - 205px)}}</style>
''' + s[s.index('<script>'):]
 s=s.replace("bar=$('input'),","").replace("e.target===pick||e.target===bar","e.target.tagName==='SELECT'")
 s=s.replace("let raw=false,row,pan;",'''let raw=false,row,pan,preferred=[5,6],shown=[],split=50;
const panels=[$('#a'),$('#b')],names=['Blender · Cycles','UE5 · 路径追踪','UE5 · 硬件 Lumen'];
panels.forEach((el,i)=>{
 names.forEach((name,j)=>el.add(new Option(name,j+5)));
 el.onchange=()=>{preferred=shown.slice();preferred[i]=Number(el.value);show()};
});''')
 s=s[:s.index(" for(const [img,link,n]")]+''' const available=[5,6,7].filter(n=>row[n]);
 shown=preferred.slice();
 for(let i=0;i<2;i++)if(!row[shown[i]])shown[i]=available.find(n=>n!==shown[1-i]);
 panels.forEach((el,i)=>{
  for(const opt of el.options)opt.disabled=!row[opt.value]||Number(opt.value)===shown[1-i];
  el.value=shown[i];
  const im=i?$('#right'):$('#left');im.alt=names[shown[i]-5];
  im.onload=()=>{if(++done===2){box.style.visibility='visible';$('#msg').textContent=''}};
  im.onerror=()=>$('#msg').textContent='图片载入失败';im.src=row[shown[i]];
 });
''' +s[s.index(' main.scrollTo'):]
 s=s[:s.index('bar.oninput=')]+s[s.index('box.onpointerdown='):]
 s=s.replace('bar.value=1000*(e.clientX-r.left)/r.width;bar.oninput()', "split=Math.max(0,Math.min(100,100*(e.clientX-r.left)/r.width));box.style.setProperty('--split',split+'%')")
 dest=c.r.root/'CompareThree.html'
 tmp=dest.with_suffix('.tmp')
 tmp.write_text(s,encoding='utf8')
 tmp.replace(dest)
if __name__=='__main__':build()
