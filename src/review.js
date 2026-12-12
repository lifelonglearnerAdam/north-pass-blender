(() => {
  const $ = id => document.getElementById(id);
  const movie = $('proof');
  const fps = 24, last = 120;
  const key = 'north-pass.review.1';
  let notes = [], frame = 1;
  const clamp = n => Math.min(last,Math.max(1,n));
  function paint(n) {
    frame = clamp(n);
    $('position').value = frame;
    $('frame').value = `${String(frame).padStart(3,'0')} / ${last}`;
  }
  function seek(n) {
    movie.pause();
    paint(n);
    movie.currentTime = (frame-1)/fps;
  }
  function update() {
    if (!movie.seeking) paint(Math.floor(movie.currentTime*fps+0.0001)+1);
  }
  movie.ontimeupdate = update;
  movie.onseeked = update;
  movie.onerror = () => { $('video-info').textContent = 'Video unavailable. Open examples/north-pass.mp4 in a local H.264 player.'; };
  $('prev').onclick = () => seek(frame-1);
  $('next').onclick = () => seek(frame+1);
  $('position').oninput = e => seek(+e.target.value);
  document.querySelectorAll('[data-seek]').forEach(b=>b.onclick=()=>seek(+b.dataset.seek));
  document.addEventListener('keydown',e=>{
    if (e.target.closest('input,textarea,select,video') || e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.key==='ArrowRight' || e.key==='ArrowLeft') {
      e.preventDefault(); seek(frame+(e.key==='ArrowRight'?1:-1));
    }
  });
  function split(at) {
    $('wipe').value=at;
    $('right').style.clipPath=`inset(0 0 0 ${at}%)`;
    $('divider').style.left=at+'%';
  }
  $('wipe').oninput = e=>split(+e.target.value);
  function addButton(parent, label, fn) {
    const button=document.createElement('button');
    button.textContent=label; button.className='secondary outline'; button.onclick=fn;
    parent.append(button);
  }
  function render() {
    $('count').value = `${notes.filter(n=>!n.done).length} open / ${notes.length}`;
    $('export').disabled=!notes.length;
    $('notes').replaceChildren();
    for (const n of notes) {
      if ($('open').checked && n.done) continue;
      const li=document.createElement('li'), text=document.createElement('span'), actions=document.createElement('div');
      actions.className='transport';text.textContent=n.text;
      addButton(actions,n.target==='frost'?`Split ${n.split}%`:`Frame ${n.frame}`,()=>{
        if(n.target==='frost') {split(n.split);$('wipe').scrollIntoView({block:'center'});}
        else {seek(n.frame);movie.scrollIntoView({block:'center'});}
      });
      addButton(actions,n.done?'Reopen':'Resolve',()=>{n.done=!n.done;save();});
      addButton(actions,'Delete',()=>{
        if(confirm('Remove this note?')) {notes=notes.filter(row=>row!==n);save();}
      });
      li.append(text,actions);$('notes').append(li);
    }
  }
  function save() {
    try { localStorage.setItem(key,JSON.stringify(notes)); }
    catch { $('status').textContent='Storage unavailable. Export before leaving.'; }
    render();
  }
  $('open').onchange=render;
  $('record').onsubmit=e=>{
    e.preventDefault();
    const text=$('message').value.trim();if(!text)return;
    movie.pause();update();
    notes.push({target:$('target').value,frame,split:+$('wipe').value,text,done:false});
    $('message').value='';save();
  };
  $('export').onclick=()=>{
    const link=document.createElement('a');
    const json=JSON.stringify({clip:'north-pass.mp4',fps,first:1,last,notes},null,2);
    link.href=URL.createObjectURL(new Blob([json],{type:'application/json'}));
    link.download='north-pass-notes.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  };
  try {
    const rows=JSON.parse(localStorage.getItem(key)||'[]');
    notes=rows.filter(n=>n && Number.isInteger(n.frame) && Number.isFinite(n.split) && typeof n.text==='string');
  } catch { $('status').textContent='Could not restore local notes.'; }
  render();
})();
