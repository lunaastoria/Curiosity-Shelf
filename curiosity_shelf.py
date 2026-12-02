#!/usr/bin/env python3
"""Curiosity Shelf - cozy library cafe. Run: python curiosity_shelf.py  ->  http://localhost:8000
No extra installs. Data is stored in your browser's localStorage."""
import http.server, socketserver, webbrowser

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Curiosity Shelf</title>

<style>  
:root{--bg:#eee6da;--card:#f8f3ea;--fg:#5a4636;--muted:#9a8574;--border:#dccfbf;--primary:#8c6a52;--pf:#fbf7f0;  
--sec:#dfe6d6;--acc:#cfdcc4;--wood:#8f6b4f;--woodd:#6b4f3b;--leaf:#6f9a72;--leafd:#517a58;--pot:#b07a5c;--water:#8db3cc;--cush:#c4948b}  
.dark{--bg:#2b241f;--card:#352d27;--fg:#ece2d4;--muted:#b3a593;--border:#4a3f36;--primary:#c9a582;--pf:#2a221d;--sec:#3b4535;--acc:#435040;--wood:#5c4535;--woodd:#463428}  
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:Nunito,system-ui,sans-serif}  
h1,h2,.disp{font-family:Fraunces,Georgia,serif;font-weight:600}.wrap{max-width:1000px;margin:auto;padding:24px 16px}  
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:16px;margin-bottom:20px;box-shadow:0 10px 30px -12px #0005}  
input,select,textarea{background:var(--bg);color:var(--fg);border:1px solid var(--border);border-radius:10px;padding:8px 10px;font:inherit}  
button{font:inherit;cursor:pointer;border:0;border-radius:999px;padding:6px 14px;background:var(--sec);color:var(--fg)}  
.pri{background:var(--primary);color:var(--pf)}.row{display:flex;gap:8px;flex-wrap:wrap}.row input{flex:1;min-width:180px}  
.grid{display:grid;gap:20px}@media(min-width:900px){.grid{grid-template-columns:1fr 300px}}  
.lbl{font-size:14px;color:var(--muted)}.books{display:flex;align-items:flex-end;gap:3px;min-height:130px;padding:16px 12px 0;overflow-x:auto}  
.plank{height:12px;background:var(--wood);border-radius:3px}.plank2{height:8px;margin:0 8px 22px;background:var(--woodd)}  
.book{width:24px;flex:none;padding:0;border-radius:3px 3px 0 0;border:1px solid #0002;position:relative;transition:transform .2s;color:#fff}  
.book:hover{transform:translateY(-8px)}.book span{position:absolute;inset:14px 0;writing-mode:vertical-rl;transform:rotate(180deg);font-size:10px;overflow:hidden;white-space:nowrap;display:flex;align-items:center;justify-content:center;font-family:Georgia}  
.floor{position:relative;height:140px;background:var(--bg);border-radius:12px;overflow:hidden}  
.cat{position:absolute;bottom:12px;background:none;padding:0;transition:left 2.4s ease-in-out;font-size:10px;color:var(--muted)}  
.bub{position:absolute;left:50%;top:-22px;white-space:nowrap;background:var(--card);border-radius:99px;padding:2px 8px;font-size:12px;color:var(--fg);animation:up 1.6s forwards}  
@keyframes up{0%{opacity:0;transform:translate(-50%,0)}20%{opacity:1}100%{opacity:0;transform:translate(-50%,-40px)}}  
.walk{animation:bob .35s infinite}@keyframes bob{50%{transform:translateY(-2px)}}  
.modal{position:fixed;inset:0;background:#0006;display:none;align-items:center;justify-content:center;padding:16px}  
.modal>div{background:var(--card);border-radius:16px;padding:20px;width:100%;max-width:440px}  
.plant{background:none;padding:0;display:flex;flex-direction:column;align-items:center;position:relative}  
.meter{width:40px;height:4px;background:var(--border);border-radius:4px;overflow:hidden;margin-top:4px}.meter i{display:block;height:100%;background:var(--water)}  
.small{font-size:12px;color:var(--muted)}  
</style></head><body><div class="wrap">  <div style="display:flex;justify-content:space-between;align-items:start"><div><h1 style="margin:0">Curiosity Shelf</h1>  
<p class="lbl">A little library cafe for things you want to learn.</p></div><button id="dm">🌙 Evening</button></div>  
<div class="card row"><input id="title" placeholder="What are you curious about?"><select id="cat"></select>  
<input id="newcat" placeholder="Category name" style="display:none;flex:0 1 160px"><button class="pri" id="add">Shelve it</button></div>  
<div class="grid"><div class="card" id="shelves"></div><div>  
<div class="card"><div style="display:flex;justify-content:space-between;align-items:center"><h2 style="margin:0;font-size:18px">The cat corner</h2>  
<div class="row"><button id="feedw">Water</button><button id="feedf" style="background:var(--acc)">Food</button></div></div>  
<div class="floor" id="floor" style="margin-top:8px"><div style="position:absolute;bottom:8px;left:8px;width:110px;height:30px;border-radius:50%;background:var(--cush)"></div>  
<div style="position:absolute;bottom:10px;right:14px;font-size:20px">🥣</div></div><p class="small">Tap a cat to pet them.</p></div>  
<div class="card"><h2 style="margin:0 0 8px;font-size:18px">Window plants</h2><div id="plants" style="display:flex;justify-content:space-around;align-items:flex-end"></div><p class="small">Tap a plant to water it.</p></div>  
</div></div></div>  
<div class="modal" id="modal"><div><div id="mbar" style="height:8px;border-radius:8px;margin-bottom:12px"></div>  
<input id="mt" class="disp" style="width:100%;font-size:22px;background:none;border:0;padding:0;margin-bottom:8px">  
<select id="mc" style="width:100%;margin-bottom:10px"></select><textarea id="mn" rows="6" style="width:100%;margin-bottom:10px" placeholder="Notes, links, questions…"></textarea>  
<div class="row" id="mbtns"></div></div></div>  
<script>  
const CATS=["Science","History","Art","Tech","Nature","Ideas","Philosophy","Psychology","Politics","Economics","Sociology","Literature","Religion","Music"];  
const COLORS=["#a7786a","#7f9a7c","#6f84a3","#c3a46c","#8b7488","#7aa0a0","#7f6a52","#b9867f"];  
const KEY="curiosity-shelf-v1",$=id=>document.getElementById(id),uid=()=>Math.random().toString(36).slice(2,10);  
let S=JSON.parse(localStorage.getItem(KEY)||"null")||{topics:[{id:uid(),title:"Why do cats purr?",category:"Nature",notes:"",status:"shelf",h:150},{id:uid(),title:"Stoicism basics",category:"Philosophy",notes:"",status:"shelf",h:165}],plants:[70,50,80],customCats:[],dark:false};  
let openId=null,dragId=null;  
const save=()=>localStorage.setItem(KEY,JSON.stringify(S));  
const color=c=>{let n=0;for(const ch of c)n=(n*31+ch.charCodeAt(0))>>>0;return COLORS[n%8]};  
const allCats=()=>CATS.concat(S.customCats);  
function fillCats(sel,val){sel.innerHTML=allCats().map(c=>`<option>${c}</option>`).join("")+(sel.id=="cat"?'<option value="__custom">+ Custom…</option>':"");if(val){if(!allCats().includes(val))sel.innerHTML+=`<option>${val}</option>`;sel.value=val}}  
const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));  
function drop(status,targetId){const id=dragId;dragId=null;if(!id||id===targetId)return;const m=S.topics.find(t=>t.id==id);let rest=S.topics.filter(t=>t.id!=id);m.status=status;  
 const i=targetId?rest.findIndex(t=>t.id==targetId):rest.length;rest.splice(i,0,m);S.topics=rest;save();render()}  
function render(){document.documentElement.classList.toggle("dark",S.dark);$("dm").textContent=S.dark?"☀️ Day":"🌙 Evening";  
 const sh=[["shelf","📚 Curiosity shelf"],["out","☕ On the reading table (taken out)"],["finished","✅ Finished rack"]];  
 $("shelves").innerHTML=sh.map(([s,l])=>{const it=S.topics.filter(t=>t.status==s);return `<div class="lbl disp">${l}</div><div class="books" data-s="${s}">${it.length?it.map(t=>`<button class="book" draggable="true" data-id="${t.id}" title="${esc(t.title)}" style="height:${t.h*.75}px;background:${color(t.category)}"><span>${esc(t.title)}</span></button>`).join(""):'<i class="small">empty…</i>'}</div><div class="plank"></div><div class="plank2"></div>`}).join("")+'<p class="small">Drag books to rearrange or move between shelves. Tap a book to open it.</p>';  
 document.querySelectorAll(".books").forEach(b=>{b.ondragover=e=>e.preventDefault();b.ondrop=e=>{e.preventDefault();const bk=e.target.closest(".book");drop(b.dataset.s,bk&&bk.dataset.id)}});  
 document.querySelectorAll(".book").forEach(b=>{b.ondragstart=()=>dragId=b.dataset.id;b.onclick=()=>openModal(b.dataset.id)});  
 $("plants").innerHTML=S.plants.map((w,i)=>`<button class="plant" data-i="${i}"><svg width="${i==1?72:60}" height="${i==1?96:80}" viewBox="0 0 60 80"><g style="transform-origin:30px 55px;transform:${w<30?"scaleY(.8) rotate(4deg)":"none"};transition:transform .6s"><path d="M30 55 C10 45,6 25,14 14 C22 28,28 40,30 55" fill="var(--leaf)"/><path d="M30 55 C50 45,54 25,46 14 C38 28,32 40,30 55" fill="var(--leafd)"/><path d="M30 55 C26 35,28 18,30 6 C34 18,34 35,30 55" fill="var(--leaf)"/></g><path d="M14 54h32l-4 24h-24z" fill="var(--pot)"/></svg><span class="meter"><i style="width:${w}%"></i></span></button>`).join("");  
 document.querySelectorAll(".plant").forEach(p=>p.onclick=()=>{const i=+p.dataset.i;S.plants[i]=Math.min(100,S.plants[i]+30);save();render();const q=document.querySelectorAll(".plant")[i];q.insertAdjacentHTML("beforeend",'<span class="bub" style="background:none">💧</span>')});}  
function openModal(id){openId=id;const t=S.topics.find(t=>t.id==id);$("modal").style.display="flex";$("mt").value=t.title;fillCats($("mc"),t.category);$("mn").value=t.notes;$("mbar").style.background=color(t.category);  
 const b=[];if(t.status=="shelf")b.push(["Take out","out"]);if(t.status=="out")b.push(["Put back","shelf"]);b.push(t.status!="finished"?["Done → finished rack","finished"]:["Move back to shelf","shelf"]);  
 $("mbtns").innerHTML=b.map(([l,s])=>`<button data-s="${s}">${l}</button>`).join("")+'<button id="del" style="background:none;color:#b0574a">Delete</button><button class="pri" id="close" style="margin-left:auto">Close</button>';  
 $("mbtns").querySelectorAll("[data-s]").forEach(x=>x.onclick=()=>{t.status=x.dataset.s;save();render();openModal(id)});  
 $("del").onclick=()=>{S.topics=S.topics.filter(x=>x.id!=id);closeModal()};$("close").onclick=closeModal}  
function closeModal(){$("modal").style.display="none";openId=null;save();render()}  
$("modal").onclick=e=>{if(e.target.id=="modal")closeModal()};  
const cur=()=>S.topics.find(t=>t.id==openId);  
$("mt").oninput=e=>{cur().title=e.target.value;save()};$("mn").oninput=e=>{cur().notes=e.target.value;save()};  
$("mc").onchange=e=>{cur().category=e.target.value;$("mbar").style.background=color(e.target.value);save()};  
$("cat").onchange=e=>$("newcat").style.display=e.target.value=="__custom"?"":"none";  
$("add").onclick=()=>{let c=$("cat").value,t=$("title").value.trim();if(c=="__custom"){c=$("newcat").value.trim();if(!c)return;if(!allCats().includes(c))S.customCats.push(c)}  
 if(!t)return;S.topics.push({id:uid(),title:t,category:c,notes:"",status:"shelf",h:140+Math.floor(Math.random()*40)});$("title").value="";$("newcat").value="";$("newcat").style.display="none";fillCats($("cat"),c);save();render()};  
$("title").onkeydown=e=>{if(e.key=="Enter")$("add").click()};$("dm").onclick=()=>{S.dark=!S.dark;save();render()};  
// cats  
const catSvg=f=>`<svg width="54" height="40" viewBox="0 0 54 40"><path d="M44 22q10-6 6-16" fill="none" stroke="${f}" stroke-width="4" stroke-linecap="round"/><ellipse cx="28" cy="26" rx="18" ry="11" fill="${f}"/><circle cx="12" cy="18" r="10" fill="${f}"/><path d="M4 12l2-10 6 7zM14 9l6-7 2 10z" fill="${f}"/><circle cx="9" cy="17" r="1.4" fill="#333"/><circle cx="15" cy="17" r="1.4" fill="#333"/><rect x="16" y="33" width="4" height="6" rx="2" fill="${f}"/><rect x="36" y="33" width="4" height="6" rx="2" fill="${f}"/></svg>`;  
const cats=[{name:"Mocha",fur:"#c49a72",x:8},{name:"Earl Grey",fur:"#7a746e",x:14}];  
cats.forEach(c=>{c.el=document.createElement("button");c.el.className="cat";c.el.title="Pet "+c.name;c.el.innerHTML=`<div class="body">${catSvg(c.fur)}</div><div>${c.name}</div>`;c.el.style.left=c.x+"%";$("floor").appendChild(c.el);c.el.onclick=()=>say(c,["purrrr 💕","😽 mrow~","💤 prrr","❤️"])});  
function say(c,o){c.el.querySelector(".body").classList.remove("walk");c.el.querySelectorAll(".bub").forEach(b=>b.remove());c.el.insertAdjacentHTML("afterbegin",`<span class="bub">${o[Math.floor(Math.random()*o.length)]}</span>`)}  
$("feedw").onclick=()=>cats.forEach(c=>say(c,["💧 slurp slurp","💦 *lap lap*","mrrp 💧"]));  
$("feedf").onclick=()=>cats.forEach(c=>say(c,["🐟 nom nom!","😻 yum!","🍗 *crunch*"]));  
setInterval(()=>cats.forEach(c=>{const b=c.el.querySelector(".body");if(Math.random()<.45){b.classList.remove("walk");return}  
 const x=Math.max(4,Math.min(85,c.x+Math.random()*40-20));b.style.transform=`scaleX(${x>c.x?-1:1})`;c.x=x;c.el.style.left=x+"%";b.classList.add("walk")}),2600);  
setInterval(()=>{S.plants=S.plants.map(w=>Math.max(0,w-1));save();if(!openId)render()},20000);  
fillCats($("cat"),"Science");render();  
</script></body></html>"""  class H(http.server.BaseHTTPRequestHandler):
def do_GET(self):
b = HTML.encode("utf-8")
self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
def log_message(self, *a): pass

if name == "main":
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("", 8000), H) as s:
print("Curiosity Shelf running at http://localhost:8000  (Ctrl+C to stop)")
try: webbrowser.open("http://localhost:8000")
except Exception: pass
try: s.serve_forever()
except KeyboardInterrupt: print("\nBye!")
