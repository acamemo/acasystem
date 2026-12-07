const { chromium } = require('playwright');
const OUT = process.env.ACA_LAB_SHOTS || require('os').tmpdir();
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
  await p.goto('http://127.0.0.1:3002/', { waitUntil: 'networkidle' });
  await p.getByRole('textbox', { name: 'Nome utente' }).fill('capo'); await p.getByRole('textbox', { name: 'Password' }).fill('prova-lab-2026');
  await p.getByRole('button', { name: 'Accedi' }).click(); await p.waitForTimeout(8000);
  const nome = p.getByRole('textbox', { name: 'Nome del profilo' });
  if (await nome.count()) { await nome.fill('Capo'); await p.getByRole('button', { name: 'Continua' }).click(); await p.waitForTimeout(8000); }
  const btns = await p.getByRole('button').allInnerTexts(); console.log(btns.filter(Boolean).slice(0,40).join(' | '));
  const t = p.getByRole('button', { name: /trova/i }).first();
  if (await t.count()) { await t.click(); await p.waitForTimeout(4000); }

  await p.getByRole('button', { name: /Presa soggiorno/ }).first().click(); await p.waitForTimeout(4000);
  await p.screenshot({ path: '' + OUT + '/05-aggiungi.png' });
  console.log('---DOPO CLIC---'); const dlg = p.getByRole('dialog'); console.log(await dlg.count() ? await dlg.first().innerText() : 'nessun dialog');
  const conf = p.getByRole('button', { name: /Conferma/ }).first();
  if (await conf.count()) { await conf.click(); await p.waitForTimeout(8000); await p.screenshot({ path: '' + OUT + '/06-conferma.png' }); console.log('---DOPO CONFERMA---'); console.log(await dlg.count() ? await dlg.first().innerText() : (await p.innerText('body')).slice(0,400)); }
  await b.close();
})();
