const { chromium } = require('playwright');
const { spawn } = require('node:child_process');
const assert = require('node:assert/strict');
const path = require('node:path');
const { once } = require('node:events');

async function test() {
  const cwd = path.resolve('unpacked', 'Narrator');
  const server = spawn(path.join(cwd,'.venv','Scripts','python.exe'), ['-u','app.py','--test'],
    {cwd, stdio:['ignore','pipe','inherit']});
  let browser;
  try {
    const [line] = await once(server.stdout, 'data');
    const url = line.toString().match(/http:\/\/127\.0\.0\.1:\d+\//)[0];
    browser = await chromium.launch({channel:'msedge',headless:true});
    console.log('Edge', browser.version(), process.platform);
    const page = await browser.newPage();
    page.on('pageerror', err => console.error(err));
    await page.goto(url);
    await page.waitForFunction(()=>document.querySelector('#body').value.length>100);
    // Keep enough audio after a 15-second jump to verify resume.
    const editor = page.locator('#body');
    await editor.fill(((await editor.inputValue()) + '\n').repeat(3));
    await page.click('#make');
    await page.waitForFunction(()=>document.querySelector('audio').duration>16,null,{timeout:240000});
    const audio = page.locator('audio');
    const time = ()=>audio.evaluate(a=>a.currentTime);
    console.log('Duration',await audio.evaluate(a=>a.duration));
    await page.evaluate(async ()=>{
      const ctx = new AudioContext();
      const meter = ctx.createAnalyser();
      ctx.createMediaElementSource(document.querySelector('audio')).connect(meter);
      meter.connect(ctx.destination);
      window.hasSignal = ()=>{
        const values = new Float32Array(meter.fftSize);
        meter.getFloatTimeDomainData(values);
        return values.some(v=>Math.abs(v)>.001);
      };
      await ctx.resume();
    });
    await audio.press('Space');
    await page.waitForFunction(()=>window.hasSignal());
    await page.waitForFunction(()=>document.querySelector('audio').currentTime>.8);
    await audio.press('Space');
    await page.waitForFunction(()=>document.querySelector('audio').paused);
    const paused = await time();
    await page.waitForTimeout(600);
    assert(Math.abs(await time()-paused)<.05);
    console.log('Audio signal, play and pause OK',paused);
    await page.click('#next');
    await page.waitForFunction(t=>Math.abs(document.querySelector('audio').currentTime-t)<.2,paused+15);
    await page.click('#back');
    await page.waitForFunction(t=>Math.abs(document.querySelector('audio').currentTime-t)<.2,paused);
    console.log('Forward and rewind OK');
    const saved = page.waitForResponse(r=>r.url().endsWith('/position') && r.ok());
    await page.click('#next');
    await saved;
    const mark = await time();
    assert(mark>=15);
    await page.reload();
    await page.waitForFunction(t=>Math.abs(document.querySelector('audio').currentTime-t)<.25,mark);
    await audio.press('Space');
    await page.waitForFunction(t=>document.querySelector('audio').currentTime>t+.3,mark);
    console.log('Restored bookmark and resumed OK',mark);
  } finally {
    server.kill();
    if (browser) await browser.close();
  }
}
test().catch(err=>{console.error(err);process.exitCode=1});
