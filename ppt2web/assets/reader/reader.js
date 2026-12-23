'use strict';
const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const {course, minutes, title} = document.body.dataset;
const prefix = 'ppt2notes.' + course + '.';
const read = (key, fallback) => {
  try { return localStorage.getItem(prefix + key) ?? fallback; }
  catch { return fallback; }
};
function save(key, value) {
  try { localStorage.setItem(prefix + key, value); } catch {}
}
const pages = all('#content section');
const titles = Object.fromEntries(pages.map(s => [s.id, s.querySelector('h1').textContent]));
const units = all('#chapters .unit');
const startOf = a => Number(a.hash.slice(2));
const contains = (a,n) => n >= startOf(a) && n <= Number(a.dataset.end || startOf(a));
const chapters = units.map(a => ({
  link: a, label: a.querySelector('.numq').textContent, bar: document.createElement('span'),
  done: read(a.hash,'0') === '1'
}));
let current, pendingHit;
for (const ch of chapters) {
  $('#segments').append(ch.bar);
  for (let i = startOf(ch.link); i <= +ch.link.dataset.end; i++) {
    const section = $('#p' + i);
    const line = section.querySelector('.chapterline');
    const tabs = document.createElement('nav');
    tabs.setAttribute('aria-label','本章小节');
    tabs.className = 'steps';
    for (let j = startOf(ch.link); j <= +ch.link.dataset.end; j++) {
      const a = document.createElement('a');
      a.href = '#p' + j;
      a.title = titles['p' + j];
      a.textContent = j - startOf(ch.link) + 1;
      a.setAttribute('aria-label','第 ' + a.textContent + ' 节 ' + a.title);
      if (j === i) a.setAttribute('aria-current','page');
      tabs.append(a);
    }
    if (tabs.childElementCount > 1) line.insertBefore(tabs, line.querySelector('a'));
  }
}
function progress() {
  const count = chapters.filter(ch => ch.done).length;
  $('#ratio').textContent = count + ' / ' + chapters.length + ' 章';
  $('#progressinfo').textContent = count === chapters.length ? '全部学完，可以回顾易错点了' : '在章节末尾标记已学完';
  for (const ch of chapters) {
    ch.bar.classList.toggle('done', ch.done);
    ch.link.classList.toggle('done', ch.done);
    ch.link.querySelector('.numq').textContent = ch.done ? '✓ 已学完' : ch.label;
  }
  if (current) {
    $('#complete').setAttribute('aria-pressed',current.done);
    $('#complete span').textContent = current.done ? '本章已学完 · 撤销' : '标记本章已学完';
  }
  const last = read('last','');
  if (Object.hasOwn(titles,last)) {
    $('#resume').href = '#' + last;
    $('#resume span').textContent = '继续阅读';
    $('#resume').title = titles[last];
  }
}
$('#complete').onclick = () => {
  current.done = !current.done;
  save(current.link.hash, current.done ? '1' : '0');
  progress();
};
function meter() {
  const range = document.documentElement.scrollHeight - innerHeight;
  $('#meter').style.width = range > 0 && $('#home').hidden ? Math.min(100,100*scrollY/range) + '%' : '0';
}
function turn(selector, n, label) {
  const link = $(selector), small = document.createElement('small');
  small.textContent = label;
  link.href = titles['p'+n] ? '#p'+n : '#home';
  link.replaceChildren(small,titles['p'+n] || '课程概览');
}
function route() {
  const id = location.hash.slice(1);
  const valid = Object.hasOwn(titles,id);
  const n = valid ? Number(id.slice(1)) : 0;
  closeVideo();
  $('#home').hidden = valid;
  $('#workspace').hidden = !valid;
  for (const p of pages) p.hidden = p.id !== id;
  document.title = valid ? titles[id] + ' · ' + title : title + ' · 在线复习';
  current = chapters.find(ch => contains(ch.link,n));
  if (current) save('last',id);
  $('#complete').hidden = !current || n !== +current.link.dataset.end;
  for (const a of all('#rail a,#drawer nav a')) {
    const active = contains(a,n);
    a.classList.toggle('active',active);
    if (active) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  turn('#prev',n-1,'← 上一页');
  turn('#next',n+1,'下一页 →');
  progress();
  scrollTo(0,0);
  if (pendingHit && pendingHit.closest('section').id === id) {
    pendingHit.scrollIntoView({block:'center'});
    pendingHit.animate([{backgroundColor:'var(--glow)'},{backgroundColor:'transparent'}],1600);
  }
  pendingHit = null;
  meter();
}
window.addEventListener('hashchange',route);
window.addEventListener('scroll',meter,{passive:true});
window.addEventListener('resize',meter);
$('#theme').onclick = () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  save('theme',root.dataset.theme);
};
document.addEventListener('click',e => {
  if (!e.target.closest('#courses summary')) $('#courses').open = false;
  const a = e.target.closest('a');
  if (a && a.getAttribute('href') === location.hash && !e.metaKey && !e.ctrlKey) {
    e.preventDefault();
    route();
  }
});
for (const d of all('dialog')) {
  d.onclick = e => {
    if (e.target.closest('a,button') || e.target === d) d.close();
  };
}
$('#jump').onclick = () => $('#drawer').showModal();

// Keep search local. Index only original handout text, excluding answers entered by the reader.
const normalize = text => text.replace(/\s+/g,'').toLowerCase();
const index = pages.map(page => {
  const items = [...page.querySelectorAll('h1,h3,h4,.q,p,li,tr,.eq,.fml,.t,pre,code,figcaption,.course span')];
  const chapter = page.querySelector('.chapterline').firstChild.textContent.trim();
  return {page, chapter, fields: items.map(node => ({node, value: normalize(node.textContent)}))};
});
const query = $('#modal input');
function search() {
  const term = normalize(query.value);
  const results = $('#results');
  results.replaceChildren();
  for (const {page,chapter,fields} of index) {
    const hit = fields.find(f => f.value.includes(term));
    if (!hit && !normalize(chapter).includes(term)) continue;
    const a = document.createElement('a'), snippet = document.createElement('small');
    a.href = '#' + page.id;
    a.textContent = titles[page.id];
    snippet.textContent = chapter;
    if (term && hit && hit.node.tagName !== 'H1') {
      const value = hit.node.textContent.replace(/\s+/g,'');
      const i = hit.value.indexOf(term);
      const highlight = document.createElement('mark');
      highlight.textContent = value.slice(i,i+term.length);
      snippet.replaceChildren((i>15?'…':'') + value.slice(Math.max(i-15,0),i), highlight,
        value.slice(i+term.length,i+term.length+40)+(value.length>i+term.length+40?'…':''));
      a.onclick = e => { if (!e.metaKey && !e.ctrlKey) pendingHit = hit.node; };
    }
    a.append(snippet);
    results.append(a);
  }
  if (!results.childElementCount) {
    const tip = document.createElement('p');
    tip.textContent = '未找到相关内容，试试更短的关键词。';
    results.append(tip);
  }
  $('#modal').scrollTop = 0;
}
function openSearch() {
  $('#drawer').close();
  $('#modal').showModal();
  query.focus();
  query.select();
  search();
}
$('#find').onclick = openSearch;
$('#browse')?.addEventListener('click', () => {
  $('.directory').scrollIntoView({block:'start'});
  $('.unit').focus({preventScroll:true});
});
query.oninput = search;
query.onkeydown = e => {
  if (e.key === 'Enter' && !e.isComposing) $('#results a')?.click();
};
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    openSearch();
  }
  if (e.key === 'Escape') $('#courses').open = false;
});

let player;
function closeVideo() {
  if (!player) return;
  player.previousElementSibling.querySelector('button').lastChild.textContent = '播放';
  player.remove();
  player = null;
}
for (const button of all('.watch')) {
  button.onclick = () => {
    if (player) return closeVideo();
    const course = button.closest('.course');
    const url = new URL(course.querySelector('a').href);
    const id = url.pathname.split('/')[2];
    const params = new URLSearchParams({page:url.searchParams.get('p') || '1',autoplay:'0'});
    if (id.startsWith('av')) params.set('aid',id.slice(2));
    else params.set('bvid',id);
    player = document.createElement('iframe');
    player.src = 'https://player.bilibili.com/player.html?' + params;
    player.title = course.querySelector('a').textContent;
    player.allowFullscreen = true;
    course.after(player);
    button.lastChild.textContent = '收起';
  };
}
const solutions = all('[data-kind=answers] h3');
all('[data-kind=quiz] textarea').forEach((box,i) => {
  const reply = document.createElement('p');
  reply.className = 'reply';
  solutions[i].after(reply);
  box.setAttribute('aria-label','第 ' + (i+1) + ' 题答案');
  box.value = read('answer.'+i,'');
  const sync = () => {
    reply.hidden = !box.value.trim();
    reply.textContent = '你的答案　' + box.value;
  };
  sync();
  box.oninput = () => { save('answer.'+i, box.value); sync(); };
});

if ($('#start')) {
  const duration = Number(minutes) * 60000;
  let remaining = +read('remaining',duration), until = +read('until',0);
  function storeTime() { save('remaining',remaining); save('until',until); }
  function tick() {
    if (until) {
      remaining = Math.max(0,until-Date.now());
      if (!remaining) { until = 0; storeTime(); }
    }
    const s = Math.ceil(remaining/1000);
    $('.timer time').textContent = [Math.floor(s/60),s%60].map(i=>String(i).padStart(2,'0')).join(':');
    $('#start').textContent = until ? '暂停' : !s ? '时间到' : remaining === duration ? '开始计时' : '继续';
    $('#start').disabled = !s;
  }
  $('#start').onclick = () => {
    tick();
    until = until ? 0 : Date.now()+remaining;
    storeTime();
    tick();
  };
  $('#reset').onclick = () => {
    until = 0;
    remaining = duration;
    storeTime();
    tick();
  };
  tick();
  setInterval(()=>{ if (until) tick(); },250);
}
route();
