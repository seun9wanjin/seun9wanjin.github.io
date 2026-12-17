(() => {
  const id = key => document.getElementById(key);
  const scrub = id('scrub'), play = id('play'), range = document.querySelectorAll('[data-days]');
  const poses = ['stand','walk','run'];
  const names = ['Standing','Walking','Running'];
  const raw = 'https://raw.githubusercontent.com/seun9wanjin/seun9wanjin.github.io/main/work-life/';
  const day = 86400000;
  let view = 90, first = 0, end = 0, cursor = 0, timer, lastHour;
  let calendar, cumulative, bars = [], polling = false;
  let profilePose = null, previewPose = null, activePose;
  const clock = new Intl.DateTimeFormat('en-GB', {timeZone:'Asia/Seoul',hourCycle:'h23',hour:'2-digit',minute:'2-digit',second:'2-digit'});
  const dateFormat = new Intl.DateTimeFormat('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
  function tick() {
    const time = clock.format(new Date());
    id('time').textContent=time;
    const hour=Number(time.slice(0,2));
    if(hour!==lastHour) { paintSky(hour); lastHour=hour; }
  }
  function showPose() {
    const saved=profilePose || 'walk';
    const name=previewPose || saved;
    const mode=previewPose?'Preview':profilePose?'Profile':'Default';
    if(name!==activePose) {
      activePose=name;
      id('sprite').innerHTML=`<g transform="translate(706 318) scale(5.45)">${renderRobot(name)}</g>`;
      id('state').textContent=names[poses.indexOf(name)];
    }
    id('pose-mode').textContent=mode;
    id('pose-mode').classList.toggle('preview',!!previewPose);
    id('profile').textContent=`${profilePose?'Profile':'Default'} · ${saved[0].toUpperCase()+saved.slice(1)}`;
    id('profile').setAttribute('aria-pressed',String(!previewPose));
    document.querySelectorAll('[data-pose]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pose===previewPose)));
  }
  function preview(name) {
    if(name!==null && !poses.includes(name))return;
    previewPose=name;
    showPose();
  }
  id('profile').onclick=()=>preview(null);
  id('companion').onclick=()=>preview(poses[(poses.indexOf(activePose)+1)%poses.length]);
  document.querySelectorAll('[data-pose]').forEach(b=>b.onclick=()=>preview(b.dataset.pose));
  const dateAt = index => dateFormat.format(Date.parse(calendar.start)+index*day);
  function position(index){
    cursor=Math.max(first,Math.min(index,end));
    scrub.value=cursor;
    id('date').textContent=dateAt(cursor);
    id('daily').textContent=`+${calendar.days[cursor]} that day`;
    id('total').textContent=cumulative[cursor].toLocaleString('en-US');
    scrub.setAttribute('aria-valuetext',`${dateAt(cursor)}, ${cumulative[cursor]} total contributions`);
    id('marker').style.left=(end===first?100:100*(cursor-first)/(end-first))+'%';
    id('latest').disabled=cursor===end;
    bars.forEach((bar,i)=>bar.classList.toggle('pending',i+first>cursor));
    growTree(cumulative[cursor]);
  }
  function timeline(){
    first=view?Math.max(0,end+1-view):0;
    scrub.min=first;
    scrub.max=end;
    scrub.disabled=play.disabled=end===first;
    const values=calendar.days.slice(first);
    const peak=Math.max(1,...values);
    id('bars').classList.toggle('dense',values.length>120);
    bars=values.map(n=>{
      const bar=document.createElement('i');
      bar.style.height=(n===0?5:14+86*Math.sqrt(n/peak))+'%';
      if(!n) bar.className='zero';
      return bar;
    });
    id('bars').replaceChildren(...bars);
    id('start').textContent=dateAt(first);
    range.forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.days)===view));
    position(cursor);
  }
  function pause(){
    clearInterval(timer);
    timer=null;
    play.title='Play history';
    play.setAttribute('aria-label',play.title);
    play.querySelector('path').setAttribute('d','M5 3v14l12-7z');
  }
  play.onclick=()=>{
    if(timer) return pause();
    if(cursor===end) position(first);
    play.title='Pause history';
    play.setAttribute('aria-label',play.title);
    play.querySelector('path').setAttribute('d','M5 3h4v14H5zM12 3h4v14h-4z');
    timer=setInterval(()=>{
      position(cursor+1);
      if(cursor===end) pause();
    },Math.max(42,Math.min(220,10000/(end-first))));
  };
  id('latest').onclick=()=>{pause();position(end)};
  scrub.oninput=()=>{pause();position(Number(scrub.value))};
  range.forEach(b=>b.onclick=()=>{
    if(!calendar) return;
    pause(); view=Number(b.dataset.days); cursor=end; timeline();
  });
  id('about').onclick=()=>{pause();id('info').showModal()};
  id('close').onclick=()=>id('info').close();
  id('info').onclick=e=>{if(e.target===id('info'))e.target.close()};
  function apply(data){
    if(data.start!=='2026-01-01'|| !/^\d{4}-\d{2}-\d{2}$/.test(data.through)||
       !Array.isArray(data.days)|| !data.days.length|| data.days.length>36525||
       data.days.length!==(Date.parse(data.through)-Date.parse(data.start))/day+1||
       !data.days.every(n=>Number.isSafeInteger(n)&&n>=0&&n<=1000000)||
       data.total!==data.days.reduce((n,v)=>n+v,0)) throw Error('Invalid calendar');
    if(calendar && data.through<calendar.through) throw Error('Older calendar');
    if(calendar && data.through===calendar.through && data.days.every((n,i)=>n===calendar.days[i]))return;
    const follow=cursor===end;
    calendar=data;
    end=data.days.length-1;
    if(follow) cursor=end;
    let count=0;
    cumulative=data.days.map(v=>count+=v);
    timeline();
  }
  async function load(url){
    const controller=new AbortController();
    const timeout=setTimeout(()=>controller.abort(),8500);
    try{
      const response=await fetch(url,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:controller.signal});
      if(!response.ok)throw Error('Feed unavailable');
      return await response.json();
    } finally {clearTimeout(timeout)}
  }
  async function refreshPose(remote){
    // Keep the feed current during previews. Only the visitor can end their preview.
    for(const base of remote?[raw,'./']:['./']){
      try{
        const data=await load(base+'life.json');
        if(!data || typeof data!=='object' || Array.isArray(data) ||
           Object.keys(data).length!==1 || !Object.hasOwn(data,'pose') ||
           !poses.includes(data.pose))continue;
        if(data.pose!==profilePose){
          profilePose=data.pose;
          showPose();
        }
        return;
      }catch{ /* Try the Pages copy, then retain the last valid pose. */ }
    }
  }
  async function refresh(){
    if(polling || document.hidden)return;
    polling=true;
    const status=id('status');
    // A bot commit can precede a Pages rebuild. Read the newest tracked files directly.
    const remote=location.hostname==='seun9wanjin.github.io';
    const base=remote?raw:'./';
    const life=refreshPose(remote);
    if(remote&&!calendar){
      try{apply(await load('./activity.json'))}catch{}
    }
    try{
      apply(await load(base+'activity.json'));
      const old=Date.now()-Date.parse(calendar.through)>day*2;
      status.className=old?'':'ok';
      status.textContent='GitHub · through '+dateAt(end);
    }catch{
      status.className='error';
      status.textContent=calendar?'Saved calendar · '+dateAt(end):'Calendar offline · retrying';
    }finally{await life;polling=false}
  }
  tick();showPose();refresh();
  setInterval(tick,1000);
  setInterval(refresh,60000);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();else refresh()});
})();
