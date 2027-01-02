// Renderiza PNGs transparentes a partir de HTML. uso: node png.js lista.json  ([{html, out, w, h}])
// Varias paginas ao mesmo tempo, reaproveitadas: antes abria uma pagina por palavra e esperava a rede parar em cada uma.
const {chromium} = require('playwright'); const fs = require('fs');
(async () => {
  const L = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch(); const ctx = await b.newContext(); let k = 0;
  async function um(p, it) {
    await p.setViewportSize({width: it.w, height: it.h});
    await p.setContent(it.html, {waitUntil: 'load'});
    await p.evaluate(async () => {   // so fotografa com as fontes prontas
      const t = document.body.innerText || 'A'; document.body.offsetHeight;
      await Promise.all(['500 20px Oswald', '700 20px Oswald', '500 20px "IBM Plex Mono"'].map(f => document.fonts.load(f, t)));
      await document.fonts.ready; await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    });
    await p.screenshot({path: it.out, omitBackground: true});
  }
  const p0 = await ctx.newPage(); if (L.length) await um(p0, L[k++]);   // a primeira baixa as fontes; as outras usam o cache
  await Promise.all([p0, ...await Promise.all([1, 2, 3, 4, 5].map(() => ctx.newPage()))].map(async p => { while (k < L.length) await um(p, L[k++]); }));
  await b.close();
})();
