// DEX Monitor · private Google Apps Script project
// Set GITHUB_TOKEN in Project Settings > Script properties before running install.
const REPO = 'aleksstrochenov-cmd/dex-monitor';
const END_SEC = 1799924617;
const API = 'https://api.github.com/repos/' + REPO + '/actions/workflows/monitor.yml';

function install() {
  const state = PropertiesService.getScriptProperties();
  if (!state.getProperty('GITHUB_TOKEN')) throw Error('Добавьте GITHUB_TOKEN в свойства скрипта');
  if (Date.now() >= END_SEC * 1000) throw Error('Период эксперимента завершён');
  const wf = JSON.parse(github_('get').getContentText());
  if (wf.state !== 'active' || wf.path !== '.github/workflows/monitor.yml') throw Error('Проверьте monitor.yml');
  tick();
  clearClock_();
  ScriptApp.newTrigger('tick').timeBased().everyMinutes(5).create();
  console.log('Триггер установлен. Интервал снимков — 30 минут.');
}

function github_(method) {
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw Error('Нет GITHUB_TOKEN');
  const opts = {method:method, followRedirects:false, muteHttpExceptions:true,
    headers:{Accept:'application/vnd.github+json', Authorization:'Bearer ' + token.trim()}};
  if (method === 'post') {
    opts.contentType = 'application/json';
    opts.payload = JSON.stringify({ref:'main'});
  }
  const response = UrlFetchApp.fetch(API + (method === 'post' ? '/dispatches' : ''),opts);
  const code = response.getResponseCode();
  if (![200,201,204].includes(code)) throw Error('GitHub ' + method + ': HTTP ' + code);
  return response;
}

function tick() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  try {
    const t = Math.floor(Date.now()/1000);
    const slot = Math.floor((t-420)/1800);
    const state = PropertiesService.getScriptProperties();
    const res = UrlFetchApp.fetch('https://raw.githubusercontent.com/' + REPO +
      '/paper-data/manifest.json?t=' + Math.floor(t/300), {muteHttpExceptions:true,followRedirects:false});
    if (res.getResponseCode() !== 200) throw Error('manifest.json HTTP ' + res.getResponseCode());
    const m = JSON.parse(res.getContentText());
    if (!m.files || m.end !== END_SEC) throw Error('Неожиданный эксперимент');
    if (m.final) { uninstall(); return; }
    const key = t >= END_SEC ? 'final' : String(slot);
    if (key !== 'final' && m.files[key]) {
      console.log('Снимок уже записан: ' + key);
      return;
    }
    const last = JSON.parse(state.getProperty('dispatch') || '{}');
    if (last.key === key && t-last.at < 900) return;
    if (t >= END_SEC+86400) { uninstall(); throw Error('Проверьте финальный отчёт'); }
    github_('post');
    state.setProperty('dispatch',JSON.stringify({key:key,at:t}));
    console.log('GitHub принял запрос для интервала ' + key);
  } finally { lock.releaseLock(); }
}

function clearClock_() {
  ScriptApp.getProjectTriggers().forEach(function(tr) {
    if (tr.getHandlerFunction() === 'tick') ScriptApp.deleteTrigger(tr);
  });
}

function uninstall() {
  clearClock_();
  const state = PropertiesService.getScriptProperties();
  state.deleteProperty('GITHUB_TOKEN');
  state.deleteProperty('dispatch');
}
