// Optional "Sign in to save" for worldmaptrainer.com (not used by the Claude version).
// Progress always stays in the browser; signing in also keeps a copy in Supabase so it follows you between devices.
const SUPABASE_URL = 'https://fvzpjxdvbqiizidsvbvf.supabase.co';
const SUPABASE_KEY = 'sb_publishable_wkxuYraiGxzrADdw-Dkggg_3CuMstax'; // public publishable key
const PROVIDERS = []; // add 'google' once it is enabled in Supabase, and 'apple' if set up

if (SUPABASE_URL && SUPABASE_KEY) start();

async function start() {
  const { createClient } = await import(window.WMT_SUPABASE_LIB || 'https://esm.sh/@supabase/supabase-js@2');
  const sb = createClient(SUPABASE_URL, SUPABASE_KEY);
  const $ = id => document.getElementById(id);
  let user = null, saveT = null, loadedFor = null;

  const css = document.createElement('style');
  css.textContent = `
.topbtns{position:absolute;top:14px;right:max(16px,calc(50% - 680px));display:flex;gap:8px;z-index:2}
.topbtns .tutbtn{position:static}
@media(max-width:640px){.topbtns{position:static;margin-bottom:8px;flex-wrap:wrap}}
.authdlg{border:0;border-radius:20px;padding:0;width:min(400px,92vw);background:var(--bg);color:var(--ink);box-shadow:0 20px 60px rgba(0,0,0,.35)}
.authdlg::backdrop{background:rgba(10,14,20,.5)}
.authdlg form{padding:22px 24px;display:flex;flex-direction:column;gap:10px}
.authdlg h2{margin:0}.authdlg p{margin:0}
.authdlg .prov{display:flex;align-items:center;justify-content:center;gap:10px;border:2px solid var(--line,#ccc);border-radius:12px;padding:11px;font:inherit;font-weight:700;background:#fff;color:#222;cursor:pointer}
.authdlg .prov:hover{border-color:var(--blue)}
.authdlg .or{text-align:center;color:var(--mute);font-size:14px}
.authdlg input{font:inherit;font-size:17px;padding:10px 12px;border-radius:10px;border:2px solid var(--line,#ccc)}
.authdlg .row{display:flex;gap:10px;justify-content:flex-end}
.authdlg .msg{min-height:1.3em;font-size:14px}
.authdlg .fine{font-size:13px;color:var(--mute)}`;
  document.head.appendChild(css);

  // Header button next to the tutorial button.
  const tut = $('tutbtn');
  const wrap = document.createElement('div'); wrap.className = 'topbtns';
  tut.parentNode.insertBefore(wrap, tut);
  const btn = document.createElement('button'); btn.className = 'tutbtn'; btn.id = 'authbtn'; btn.setAttribute('aria-haspopup', 'dialog');
  wrap.append(btn, tut);

  const NAMES = { google: 'Google', apple: 'Apple' };
  const ICONS = {
    google: '<svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9 3.5l6.7-6.7C35.6 2.4 30.2 0 24 0 14.6 0 6.6 5.4 2.6 13.3l7.8 6C12.3 13.4 17.6 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.3 5.5-4.8 7.2l7.5 5.8c4.4-4.1 7.1-10.1 7.1-17.5z"/><path fill="#FBBC05" d="M10.4 28.7c-.5-1.4-.7-3-.7-4.7s.3-3.2.7-4.7l-7.8-6C.9 16.6 0 20.2 0 24s.9 7.4 2.6 10.7l7.8-6z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.5-5.8c-2.1 1.4-4.8 2.3-8.4 2.3-6.4 0-11.7-3.9-13.6-9.6l-7.8 6C6.6 42.6 14.6 48 24 48z"/></svg>',
    apple: '<svg width="16" height="18" viewBox="0 0 384 512" aria-hidden="true"><path fill="#000" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'
  };
  const dlg = document.createElement('dialog'); dlg.className = 'authdlg'; dlg.setAttribute('aria-labelledby', 'authttl');
  document.body.appendChild(dlg);

  function drawOut() {
    dlg.innerHTML = `<form method="dialog"><h2 id="authttl">Sign in to save</h2>
      <p>Keep your progress safe and pick up where you left off on any device. You don't need an account to use the site.</p>
      ${PROVIDERS.map(p => `<button type="button" class="prov" data-p="${p}">${ICONS[p]}Continue with ${NAMES[p]}</button>`).join('')}
      <div class="or">${PROVIDERS.length ? 'or get a sign-in link by email' : 'Get a sign-in link by email'}</div>
      <input id="authmail" type="email" autocomplete="email" placeholder="you@example.com" aria-label="Email address">
      <button type="button" class="prov" id="authsend">Email me a sign-in link</button>
      <p class="msg" id="authmsg" role="status"></p>
      <p class="fine">Progress you've already made in this browser is kept and added to your account. See the <a href="privacy.html">privacy policy</a>.</p>
      <div class="row"><button value="cancel">Close</button></div></form>`;
    dlg.querySelectorAll('[data-p]').forEach(b => b.onclick = async () => {
      const { error } = await sb.auth.signInWithOAuth({ provider: b.dataset.p, options: { redirectTo: location.origin + location.pathname } });
      if (error) $('authmsg').textContent = 'Sign-in failed: ' + error.message;
    });
    const send = async () => {
      const email = $('authmail').value.trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { $('authmsg').textContent = 'Enter a valid email address.'; return; }
      $('authsend').disabled = true; $('authmsg').textContent = 'Sending…';
      const { error } = await sb.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + location.pathname } });
      $('authsend').disabled = false;
      $('authmsg').textContent = error ? 'Could not send the link: ' + error.message : `Check ${email} for a sign-in link. You can close this window.`;
    };
    $('authsend').onclick = send;
    $('authmail').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); send(); } };
  }
  function drawIn() {
    const name = user.user_metadata?.full_name || user.email || 'your account';
    dlg.innerHTML = `<form method="dialog"><h2 id="authttl">Your account</h2>
      <p>Signed in as <b></b>. Your progress is saved to your account and in this browser.</p>
      <p class="msg" id="authmsg" role="status"></p>
      <div class="row"><button type="button" id="authout">Sign out</button><button value="cancel">Close</button></div></form>`;
    dlg.querySelector('b').textContent = name;
    $('authout').onclick = async () => { await sb.auth.signOut(); dlg.close(); };
  }
  function render() {
    btn.textContent = user ? '✓ Signed in' : 'Sign in to save';
    window.WMT?.note(user ? `Progress is saved to your account (${user.email || 'signed in'}) and in this browser.` : 'Progress is saved in this browser. Sign in to keep it safe and use it on other devices.');
  }
  btn.onclick = () => { user ? drawIn() : drawOut(); dlg.showModal(); };

  async function pull() {
    if (!user || loadedFor === user.id) return;
    loadedFor = user.id;
    const { data, error } = await sb.from('progress').select('data').eq('user_id', user.id).maybeSingle();
    if (!error && data?.data) window.WMT.merge(data.data); // merges and saves, which pushes the combined copy
    else push(true);
  }
  async function push(now) {
    if (!user) return;
    clearTimeout(saveT);
    const go = () => sb.from('progress').upsert({ user_id: user.id, data: window.WMT.getP(), updated_at: new Date().toISOString() });
    if (now) await go(); else saveT = setTimeout(go, 1500);
  }
  const hook = () => { if (window.WMT) window.WMT.onSave = () => push(false); };
  hook(); addEventListener('DOMContentLoaded', hook);

  sb.auth.onAuthStateChange((_e, session) => {
    user = session?.user || null;
    if (!user) loadedFor = null;
    render();
    if (user) setTimeout(pull, 0);
  });
  render();
}
