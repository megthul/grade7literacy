"""Builds classroom/Index.html (the Google Apps Script page) from the demo ../index.html.

The demo keeps everything in one browser with sample students. The classroom build
swaps browser storage for the Apps Script server (Code.gs), so the signed-in Google
account decides the view and student work reaches the teacher's Google Sheet.

Run from the repository root:  python3 classroom/build.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")


def swap(old, new, count=1):
    global src
    found = src.count(old)
    if found != count:
        raise SystemExit(f"Expected {count} match(es), found {found}: {old[:70]!r}")
    src = src.replace(old, new)


# Header: sign-in status and save indicator; mode switch is kept for teachers only.
swap('<span class="muted small">Grade 7 word study · pilot prototype</span>',
     '<span class="muted small" id="who">Grade 7 word study</span><span class="small" id="sync" aria-live="polite"></span>')
swap('<button id="mStudent" aria-pressed="true">Student</button>',
     '<button id="mStudent" aria-pressed="false">Try as student</button>')
swap('<button id="mTeacher" aria-pressed="false">Teacher</button>',
     '<button id="mTeacher" aria-pressed="true">Teacher</button>')

# Storage: replace localStorage with diff-based sync to the server.
swap("function load(){try{const r=localStorage.getItem(KEY);return r?JSON.parse(r):null}catch(e){return null}}\nfunction save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}",
r"""function load(){return null}
let ROLE='student',ME=null,EMAIL='',SHEET='';
const SYNC={rec:new Set(),oral:new Set(),obs:new Set(),ext:new Set(),stu:{},over:{},set:''};
const snapStu=st=>{const o={};Object.keys(st).forEach(k=>{if(k!=='email')o[k]=JSON.stringify(st[k]===undefined?null:st[k])});return o};
function markAll(){SYNC.rec=new Set(S.records.map(r=>r.id));['oral','obs','ext'].forEach(n=>SYNC[n]=new Set(S[n].map(r=>r.id)));SYNC.stu={};Object.values(S.students).forEach(st=>SYNC.stu[st.id]=snapStu(st));SYNC.over=JSON.parse(JSON.stringify(S.over));SYNC.set=JSON.stringify(S.settings)}
function server(fn,args){return new Promise((res,rej)=>{const g=window.google&&google.script&&google.script.run;if(!g)return rej(new Error('NO_SERVER'));g.withSuccessHandler(res).withFailureHandler(rej)[fn](...(args||[]))})}
function syncMsg(s){const el=document.getElementById('sync');if(!el)return;el.textContent={saving:'Saving…',saved:'All work saved',error:'Not saved yet. Retrying…'}[s]||'';el.style.color=s==='error'?'var(--pre)':'var(--soft)'}
function diffPayload(){const p={students:{},records:S.records.filter(r=>!SYNC.rec.has(r.id))};
 ['oral','obs','ext'].forEach(n=>p[n]=S[n].filter(r=>!SYNC[n].has(r.id)));
 Object.values(S.students).forEach(st=>{const now=snapStu(st),was=SYNC.stu[st.id]||{},ch={};let any=false;
  new Set([...Object.keys(now),...Object.keys(was)]).forEach(k=>{const a=now[k]===undefined?'null':now[k],b=was[k]===undefined?'null':was[k];if(a!==b){ch[k]=JSON.parse(a);any=true}});if(any)p.students[st.id]=ch});
 p.over={};new Set([...Object.keys(S.over),...Object.keys(SYNC.over)]).forEach(k=>{if(JSON.stringify(S.over[k]||null)!==JSON.stringify(SYNC.over[k]||null))p.over[k]=S.over[k]||null});
 p.settings=JSON.stringify(S.settings)!==SYNC.set?S.settings:null;
 const empty=!p.records.length&&!p.oral.length&&!p.obs.length&&!p.ext.length&&!Object.keys(p.students).length&&!Object.keys(p.over).length&&!p.settings;
 return empty?null:JSON.parse(JSON.stringify(p))}
let saveT=null,inFlight=false,again=false,pending=false;
function save(){pending=true;syncMsg('saving');clearTimeout(saveT);saveT=setTimeout(flush,250)}
function flush(){if(inFlight){again=true;return Promise.resolve()}const p=diffPayload();if(!p){pending=false;syncMsg('saved');return Promise.resolve()}
 inFlight=true;syncMsg('saving');
 return server('sync',[p]).then(()=>{p.records.forEach(r=>SYNC.rec.add(r.id));['oral','obs','ext'].forEach(n=>p[n].forEach(r=>SYNC[n].add(r.id)));
  Object.keys(p.students).forEach(id=>{const was=SYNC.stu[id]||(SYNC.stu[id]={});Object.keys(p.students[id]).forEach(k=>was[k]=JSON.stringify(p.students[id][k]))});
  Object.keys(p.over).forEach(k=>{if(p.over[k])SYNC.over[k]=p.over[k];else delete SYNC.over[k]});if(p.settings)SYNC.set=JSON.stringify(p.settings);
  inFlight=false;if(again||diffPayload()){again=false;return flush()}pending=false;syncMsg('saved')})
 .catch(()=>{inFlight=false;syncMsg('error');setTimeout(flush,6000)})}
window.addEventListener('beforeunload',e=>{if(pending||inFlight){e.preventDefault();e.returnValue=''}});""")

# Student picker: only teachers see it (to try lessons as a student).
swap("""function renderWho(){
 app.innerHTML=`<div class="stage wrap"><h1>Who's working today?</h1><p class="muted">Tap your student number. Your progress is private: only you and your teacher see it.</p>
 <div class="who">${Object.values(S.students).map(s=>`<button data-s="${s.id}">${esc(s.label)}<small>${s.id==='S08'?'New: start here for the demo':MODE[nextActivity(s.id).mode]}</small></button>`).join('')}</div>
 <p class="small muted" style="margin-top:22px">Sample data: all students are fictional. On a shared device, progress is saved in this browser only.</p></div>`;
 app.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{SID=b.dataset.s;render()});
}""",
"""function renderWho(){
 if(ROLE!=='teacher'){SID=ME;return renderHome()}
 app.innerHTML=`<div class="stage wrap"><h1>Try it as a student</h1><p class="muted">Use the test student to try lessons yourself. You can also work alongside a student on their own record; anything answered here saves to that student.</p>
 <div class="who"><button data-s="TEST">Test student<small>Your practice record</small></button>${Object.values(S.students).filter(s=>s.id!=='TEST').map(s=>`<button data-s="${esc(s.id)}">${esc(s.label)}<small>${MODE[nextActivity(s.id).mode]}</small></button>`).join('')}</div></div>`;
 app.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{const id=b.dataset.s;if(id==='TEST'&&!S.students.TEST){S.students.TEST={id:'TEST',label:'Test student',start:null,place:null,assign:null};save()}SID=id;render()});
}""")
swap('<button class="btn ghost sm" id="sw">Not you?</button>',
     "${ROLE==='teacher'?'<button class=\"btn ghost sm\" id=\"sw\">Switch student</button>':''}")
swap(" $('#sw').onclick=()=>{SID=null;render()};\n const g=$('#go');",
     " const sw=$('#sw');if(sw)sw.onclick=()=>{SID=null;render()};\n const g=$('#go');")

# Student home: add "My scores" (their own results only).
swap(""" <h3 style="margin-top:26px">My path</h3><div class="path">${studentPath(SID)}</div>`:''}""",
""" <h3 style="margin-top:26px">My path</h3><div class="path">${studentPath(SID)}</div>${myScores(SID)}`:''}""")
swap("function renderHome(){",
"""const KIDST={need:'Not enough yet',learn:'Practising',ready:'Got it',secure:'Secure'};
function myScores(sid){const rows=LESSONS.filter(L=>hasSession(sid,L.id)).map(L=>`<tr><td data-l="Skill">${esc(L.short)}</td>${ALL.map(k=>{const v=strandStatus(sid,L.id,k);return `<td data-l="${{dec:'Reading patterns',spell:'Spelling',morph:'Word parts'}[k]}">${v.all?v.allC+' of '+v.all:'–'}<div class="small muted">${KIDST[v.st]}</div></td>`}).join('')}</tr>`).join('');
 return rows?`<h3 style="margin-top:26px">My scores</h3><p class="small muted">First tries on new words in your independent checks.</p><div class="scroll"><table class="stack"><thead><tr><th>Skill</th><th>Reading patterns</th><th>Spelling</th><th>Word parts</th></tr></thead><tbody>${rows}</tbody></table></div>`:''}
function renderHome(){""")

# Teacher: sign-in note, sheet link, refresh, empty class.
swap("""el.innerHTML=`<p class="note">Teacher view. In a classroom rollout this would sit behind teacher sign-in. Today in the app:""",
"""if(!ids.length){el.innerHTML=`<h1>No students yet</h1><p>Post the web app link in Google Classroom. Each student appears here after they open it while signed in with their school Google account.</p><p class="small muted">Signed in as ${esc(EMAIL)}. <a href="${esc(SHEET)}" target="_blank" rel="noopener">Open the data Sheet</a></p>`;return}
 el.innerHTML=`<p class="note">Signed in as ${esc(EMAIL)} (teacher). Student work saves to <a href="${esc(SHEET)}" target="_blank" rel="noopener">your Google Sheet</a>. <button class="btn ghost sm" id="refresh">Refresh student work</button><br>Today in the app:""")
swap(""" el.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{FILTER=b.dataset.f;renderTeacher()});""",
""" el.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{FILTER=b.dataset.f;renderTeacher()});
 $('#refresh').onclick=()=>{$('#refresh').textContent='Refreshing…';flush().then(bootApp)};""")
swap("function tStudent(el){\n const st=S.students[SEL],a=nextActivity(SEL);",
"""function tStudent(el){
 if(!S.students[SEL])SEL=Object.keys(S.students)[0];if(!SEL){el.innerHTML='<p>No students yet.</p>';return}
 const st=S.students[SEL],a=nextActivity(SEL);""")
swap(""" <h1 style="margin-top:18px">${esc(st.label)}</h1>""",
""" <h1 style="margin-top:18px">${esc(st.label)}</h1><form class="row small" id="rnF" style="margin-bottom:12px"><span class="muted">${esc(st.email||'')}</span><input type="text" id="rnT" value="${esc(st.label)}" aria-label="Display name" style="max-width:220px"><button class="btn ghost sm">Rename</button></form>""")
swap(""" $('#obF').onsubmit=e=>""",
""" $('#rnF').onsubmit=e=>{e.preventDefault();const v=$('#rnT').value.trim();if(v){st.label=v;save();renderTeacher()}};
 $('#obF').onsubmit=e=>""")
swap("function tSummary(el){\n const st=S.students[SEL];",
"function tSummary(el){\n if(!S.students[SEL])SEL=Object.keys(S.students)[0];if(!SEL){el.innerHTML='<p>No students yet.</p>';return}\n const st=S.students[SEL];")
swap("""<div class="box"><h3>Data</h3><p class="small">Saved only in this browser (localStorage key <code>${KEY}</code>). Nothing is sent anywhere.</p><div class="row"><button class="btn ghost sm" id="rs">Reset to sample data</button></div><p class="small muted" id="rsMsg"></p></div>`;""",
"""<div class="box"><h3>Data</h3><p class="small">Saved to <a href="${esc(SHEET)}" target="_blank" rel="noopener">your Google Sheet</a>. Each student's browser only ever receives that student's own records. To add a co-teacher, add their email to the TEACHER_EMAILS script property (see SETUP.md).</p></div>`;""")
swap("""\n let armed=false;$('#rs').onclick=()=>{if(!armed){armed=true;$('#rs').textContent='Click again to erase all changes';return}seedState();renderTeacher()};""", "")
swap("""<b>${learn}</b>students need a reteach or teacher check""", """<b>${learn}</b>students need a reteach or teacher check""")

# Boot from the server instead of sample data.
swap("S=load();if(!S||!S.records)seedState();",
r"""function bootApp(){
 if(!S)app.innerHTML='<div class="stage wrap"><p class="muted">Loading Lakeshore Grade 7 Literacy Support…</p></div>';
 return server('boot').then(b=>{ROLE=b.role;ME=b.sid;EMAIL=b.email;SHEET=b.sheetUrl||'';S=b.state;
  S.settings=Object.assign({x:4,y:5,min:3,oral:90,offset:0},S.settings);
  Object.values(S.students).forEach(st=>{['start','place','assign'].forEach(k=>{if(st[k]===undefined)st[k]=null})});
  markAll();syncMsg('saved');
  $('#who').textContent=ROLE==='teacher'?'Teacher · '+EMAIL:'Signed in as '+EMAIL;
  if(ROLE==='student'){const m=document.querySelector('.modes');if(m)m.remove();view='student';SID=ME;RUN=null}
  else{if(!S.students[SEL])SEL=Object.keys(S.students).find(id=>id!=='TEST')||Object.keys(S.students)[0]||null;if(view!=='student')view='teacher';$('#mStudent').setAttribute('aria-pressed',view==='student');$('#mTeacher').setAttribute('aria-pressed',view==='teacher')}
  render()})
 .catch(e=>{const m=String(e&&e.message||e);
  app.innerHTML=`<div class="stage wrap"><h1>${m.includes('SIGN_IN')?'Please sign in':'The app couldn\'t load'}</h1><p>${m.includes('SIGN_IN')?'Google did not tell the app which account you are using. This happens when you are signed in to more than one Google account, or with an account from a different organization than the teacher. Sign out of all Google accounts, sign back in with only your school account, then open this link again.':m.includes('NO_SERVER')?'This page runs inside the Google Apps Script web app. See classroom/SETUP.md.':'Check your connection and reload the page.'}</p></div>`})}
S=null;let view0=bootApp();""")
swap("render();\n}\n</script>", "}\n</script>")
swap("let view='student',SID=null,RUN=null;", "let view='teacher',SID=null,RUN=null;")

out = "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><base target=\"_top\">\n" + src.replace("<style>", "<style>\nbody{margin:0}", 1).replace("</style>\n", "</style>\n</head><body>\n", 1) + "\n</body></html>\n"
(ROOT / "classroom" / "Index.html").write_text(out, encoding="utf-8")
print("Wrote classroom/Index.html")
