// Draws the link-preview picture from the game's own paintings. Usage: share.js URL OUT.jpg
const { chromium } = require('playwright');
(async () => {
  const [url, out] = process.argv.slice(2), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.goto(url); await p.waitForTimeout(600);
  await p.evaluate(() => { document.body.innerHTML = `<div style="position:fixed;inset:0;display:flex;overflow:hidden"><div style="flex:1;padding:96px 0 0 76px"><div style="font:300 138px/1 var(--head)">Tsugi</div><div style="font:500 42px/1.25 var(--head);margin-top:46px">Японские слова<br>только ромадзи</div><div style="font-size:29px;color:var(--wash);margin-top:24px;line-height:1.35">Тихая игра с озвучкой.<br>Бесплатно.</div></div><div style="width:620px;position:relative"><img src="img/torii.webp" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 16%;-webkit-mask:linear-gradient(90deg,transparent,#000 120px)"></div></div>`; });
  await p.waitForTimeout(700); await p.screenshot({ path: out, type: 'jpeg', quality: 84 }); await b.close();
})();
