// Ad loading and ad-free codes for worldmaptrainer.com (not used by the Claude version).
(() => {
  const PUB = 'ca-pub-4727400845927617';
  // SHA-256 of 'wmt:' + code (uppercase, no dashes or spaces). Add a code: run build-scripts/noadcode.py.
  const CODES = ["e0eea26c57a033d2cbcf907d9908edeb03d93a628294933a6ef81883e0d27f35", "dc9d6ebc93c91f138411aaf1dcae46501e6f4ddc598c1a0e8f4cfdb706821ff3", "0bf5618ae7179ea6c30d7ee6da27d8edaa5b3c5fef67068ea1cf20a1f8b6d5d2", "b856c7e2f6373a58a5defb17fd622ea2bf797467291d2cdf25081bcc2b9304dc", "64e5ac5f9aec87a1d89ee97f44bcfff1332a7a32b8f98d4292edf5abbdb026cd", "745480f0391f7845a91e06d957b9539014bf71251cb2a10919a41b36fd7ec324"];
  const KEY = 'wmt-noads';
  const norm = c => (c || '').toUpperCase().replace(/[\s-]/g, '');
  const hash = async c => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('wmt:' + norm(c))))].map(b => b.toString(16).padStart(2, '0')).join('');
  const check = async c => CODES.includes(await hash(c));
  let noads = false;
  try { noads = localStorage.getItem(KEY) === '1'; } catch (e) {}
  window.WMT_ADS = !noads;
  const q = new URLSearchParams(location.search).get('code');
  if (q) {
    check(q).then(ok => {
      if (ok) { try { localStorage.setItem(KEY, '1'); } catch (e) {} }
      const u = new URL(location.href); u.searchParams.delete('code');
      history.replaceState(null, '', u);
      if (ok && !noads) location.reload();
    });
  }
  if (!noads) {
    const s = document.createElement('script');
    s.async = true; s.crossOrigin = 'anonymous';
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + PUB;
    document.head.appendChild(s);
  }
  addEventListener('DOMContentLoaded', () => {
    const f = document.querySelector('footer'); if (!f) return;
    const a = document.createElement('a'); a.href = '#'; a.id = 'noadlink';
    a.textContent = noads ? 'Ad-free ✓ (turn ads back on)' : 'Remove ads with a code';
    f.append(' ', a);
    const d = document.createElement('dialog'); d.className = 'pal'; d.style.width = 'min(420px,92vw)';
    d.innerHTML = `<form method="dialog" style="padding:22px 24px"><h2 style="margin:0 0 6px">Remove ads</h2>
      <p style="margin:0 0 14px">Enter your ad-free code. Ads stay off in this browser from now on.</p>
      <input id="noadin" autocomplete="off" spellcheck="false" placeholder="Enter code" style="width:100%;box-sizing:border-box;font:inherit;font-size:18px;padding:10px 12px;border-radius:10px;border:2px solid var(--line,#ccc);text-transform:uppercase">
      <p id="noadmsg" role="status" style="min-height:1.4em;margin:8px 0 0"></p>
      <div style="display:flex;gap:10px;justify-content:flex-end;margin-top:10px"><button value="cancel" type="submit">Cancel</button><button id="noadgo" type="button" style="font-weight:700">Apply code</button></div></form>`;
    document.body.appendChild(d);
    const go = async () => {
      const msg = d.querySelector('#noadmsg');
      if (await check(d.querySelector('#noadin').value)) { try { localStorage.setItem(KEY, '1'); } catch (e) {} msg.textContent = 'Code accepted. Reloading without ads…'; setTimeout(() => location.reload(), 700); }
      else msg.textContent = "That code isn't valid. Check it and try again.";
    };
    d.querySelector('#noadgo').onclick = go;
    d.querySelector('#noadin').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); go(); } };
    a.onclick = e => {
      e.preventDefault();
      if (noads) { if (confirm('Turn ads back on in this browser?')) { try { localStorage.removeItem(KEY); } catch (e) {} location.reload(); } return; }
      d.querySelector('#noadmsg').textContent = ''; d.showModal(); d.querySelector('#noadin').focus();
    };
  });
})();
