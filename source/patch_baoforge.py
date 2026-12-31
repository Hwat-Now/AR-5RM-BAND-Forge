import re,json,base64,hashlib
W='/home/claude/w2'
s=open(W+'/out/BaoForge with bands.html',encoding='utf-8',newline='').read()
def once(old,new,count=1):
    global s
    assert s.count(old)==count,(old[:70],s.count(old)); s=s.replace(old,new)

# 1. drop the two one-off scripts (the clear one held one radio's checksums)
a=s.rindex('<script>\n/* Read only: copies the startup animation area'); b=s.rindex('</body>'); s=s[:a]+s[b:]

# 2. the built-in looks are now the builds with bands
def build(label,uid):
    name='RETICLE' if uid=='current' else uid.upper()
    d=open(f'{W}/out/{label}/{label}_BANDS_{name}.BF','rb').read()
    return d,hashlib.sha256(d).hexdigest()
i=s.index('const BUNDLED_UIS = '); j=s.index('\n',i); line=s[i:j]
known={}; dec=json.JSONDecoder()
for radio,label in (('ar5rm','AR-5RM'),('yp07','YP07')):
    k=line.index(f' {radio}: "')+len(radio)+3
    text,_=dec.raw_decode(line[k:]); data=json.loads(text)
    items=[(u['id'],u) for u in data] if isinstance(data,list) else list(data.items())
    assert len(items)==30,(radio,len(items))
    names={u['id']:u['name'] for u in json.loads(dec.raw_decode(line[line.index(' ar5rm: "')+8:])[0])}
    for uid,u in items:
        d,h=build(label,uid)
        assert line.count(u['b64'])==1 and line.count(u['sha256'])==1,(radio,uid)
        line=line.replace(u['b64'],base64.b64encode(d).decode()).replace(u['sha256'],h)
        extra=' for YP07' if radio=='yp07' else ''
        known[h]=[radio,f'AR-5RM Radio Mod{extra} with bands and the {names[uid]} UI']
s=s[:i]+line+s[j:]
once('const KNOWN_FIRMWARE = {\n','const KNOWN_FIRMWARE = {\n'+''.join(f'  "{h}": {json.dumps(v)},\n' for h,v in known.items()))

# 3. the firmware picked by default on the AR-5RM and YP07 is the Reticle build with bands
i=s.index('const BUNDLED_FIRMWARE = '); j=s.index('\n',i); line=s[i:j]
for radio,label in (('ar5rm','AR-5RM'),('yp07','YP07')):
    m=f' {radio}: "'
    if m not in line: continue
    k=line.index(m)+len(m)-1; text,n=dec.raw_decode(line[k:]); o=json.loads(text)
    d,h=build(label,'current')
    o.update(name=f'{label} Reticle with bands',title=f'{label} with bands',sha256=h,b64=base64.b64encode(d).decode())
    line=line[:k]+json.dumps(json.dumps(o))+line[k+n:]
    print('default firmware replaced for',radio)
s=s[:i]+line+s[j:]

# 4. name it as a fork; no self-update or release checks that would bring back firmware without bands
once('<title>BaoForge</title>','<title>BaoForge with Bands (unofficial)</title>')
once('<span class="brand-name">BaoForge</span>','<span class="brand-name">BaoForge <small style="font-weight:400;opacity:.7">+ bands</small></span>')
once('if (selfAuto()) checkSelf(false);','/* Fork: no automatic update, it would replace this file with one without bands. */')
once('</head>','<style>#updatesBtn, #page-updates, #selfStrip { display: none !important; }</style>\n</head>')

# 5. say which choices have bands
once('<div id="fwPane" hidden>\n','<div id="fwPane" hidden>\n          <p class="strip" data-has="bands">These downloads are the original projects\' files. For custom bands on the AR-5RM or YP07, use <b>Looks</b>.</p>\n')
once("<p class=\"muted\">This project's firmware with different screens.","<p class=\"muted\">The AR-5RM firmware with different screens (the AR-5RM and YP07 choices include custom bands).")

# 6. the animation area tools, inside Appearance > Startup animation
card='''        <div id="animationPanel" class="panel pad"></div>
        <details id="animArea" class="panel pad" style="margin-top:16px">
          <summary><b>Animation won't write because the area "isn't blank"?</b></summary>
          <p class="muted">BaoForge won't overwrite data it didn't put there. Other firmware or apps (Beowulf, Kestrel, Yetifeng) can leave data in this part of the radio's memory. You can save a copy and then erase just this area.</p>
          <p class="muted"><b>Erasing removes whatever those projects stored there, and BaoForge can't put the copy back.</b> Channels and calibration are stored elsewhere.</p>
          <div class="toolbar">
            <button type="button" id="animAreaSave">1. Save a copy</button>
            <button type="button" id="animAreaClear" disabled>2. Erase the area</button>
          </div>
          <p id="animAreaStatus" role="status">Turn the radio on normally with the cable in.</p>
        </details>
'''
once('        <div id="animationPanel" class="panel pad"></div>\n',card)
once('CPS didn\'t write what is there, so nothing was changed.")',
     'CPS didn\'t write what is there, so nothing was changed. See the help under the animation editor.")')
tools='''<script>
/* Save and erase the startup animation area (0x2A000 bytes at 0x1C5000). Erasing needs a copy saved first in this
   session, and only goes ahead if every 4 KB sector on the radio still matches that copy or is already blank. */
(() => {
  let copy = null;
  const say = text => { $("animAreaStatus").textContent = text; };
  const blank = bytes => bytes.every(v => v === 0xFF);
  const same = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
  async function readArea(link, label) {
    const area = new Uint8Array(ANIM_REGION);
    for (let at = 0; at < ANIM_REGION; at += ANIM_READ_BYTES) {
      const { data } = await link.send(FLASH_READ, (ANIM_BASE + at) / FLASH_BLOCK);
      if (data.length !== ANIM_READ_BYTES) throw new Error("The radio sent an unexpected flash reply.");
      area.set(data, at);
      if (at % 4096 === 0) say(label + " " + Math.round(100 * at / ANIM_REGION) + "%");
    }
    return area;
  }
  async function run(work) {
    if (busy) { say("Wait until the radio is done, then try again."); return; }
    setBusy(true);
    $("animAreaSave").disabled = $("animAreaClear").disabled = true;
    try { await work(); } catch (e) { say(describeError(e)); }
    setBusy(false);
    $("animAreaSave").disabled = false;
    $("animAreaClear").disabled = !copy;
  }
  $("animAreaSave").addEventListener("click", () => run(async () => {
    let area;
    await getPort();
    await withLink(async link => {
      try { await animProbe(link); area = await readArea(link, "Reading"); } finally { await link.end(); }
    });
    if (blank(area)) { copy = null; say("The area is already blank. Nothing to erase."); return; }
    const name = `animation-area-copy-${stamp()}.bin`;
    if (await saveFile(name, area, "application/octet-stream") === false) { say("The copy wasn't saved."); return; }
    copy = area;
    say(`Saved ${name}. Check that it's in your downloads, then erase.`);
  }));
  $("animAreaClear").addEventListener("click", () => run(async () => {
    await getPort();
    /* Ask before connecting: the radio restarts if the cable stays quiet while a question is open. */
    if (!confirm("Erase the startup animation area? Anything other firmware or apps stored there will be gone and can't be put back from BaoForge. Keep the radio on and the cable in until it finishes.")) { say("Nothing was erased."); return; }
    await withLink(async link => {
      try {
        await animProbe(link);
        const area = await readArea(link, "Checking");
        for (let at = 0; at < ANIM_REGION; at += ANIM_SECTOR) {
          const now = area.subarray(at, at + ANIM_SECTOR);
          if (!blank(now) && !same(now, copy.subarray(at, at + ANIM_SECTOR))) throw new Error("This radio doesn't match the saved copy, so nothing was erased. Save a new copy first.");
        }
        const empty = new Uint8Array(ANIM_CHUNK).fill(0xFF);
        for (let at = 0; at < ANIM_REGION; at += ANIM_SECTOR) {
          await animChunkWrite(link, at / ANIM_CHUNK, empty);   // the first chunk of a sector erases the sector
          say("Erasing " + Math.round(100 * (at + ANIM_SECTOR) / ANIM_REGION) + "%");
        }
        if (!blank(await readArea(link, "Verifying"))) throw new Error("The area isn't completely blank. Press Erase again.");
        copy = null;
        say("Erased and checked. You can write your animation now.");
      } finally { await link.end(); }
    });
  }));
})();
</script>
'''
k=s.rindex('</body>'); s=s[:k]+tools+s[k:]
once('<head>','<head>\n<!-- Modified 2026-12-31 from BaoForge 0.4.1 by Pyrodrifter (GPL-3.0): custom channel bands (after jakegarrett13-afk\'s UV-5RM Radio Mod),\n     animation area tools, and no self-update. Unofficial fork. -->')
open('BaoForge-with-bands.html','w',encoding='utf-8',newline='').write(s)
