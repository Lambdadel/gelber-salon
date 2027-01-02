(()=>{ const i=SCENES.findIndex(s=>s.id==="zw"); SCENES.splice(i+1,0,...B2.SCENES); SCENES[i].pages.push(...B2.INTRO);
 Object.assign(MAPS,B2.MAPS); Object.assign(H,B2.H); Object.assign(NSC,B2.NSC); Object.assign(FOES,B2.FOES); Object.assign(BLICK,B2.BLICK); Object.assign(SCNSC,B2.SCNSC); Object.assign(TEXTS,B2.TEXTS);
 for(const k in B2.WIRKUNG) (BLICK_NEU[k]=BLICK_NEU[k]||[]).push(["Band 2",B2.WIRKUNG[k]]);
 WORLD.push(...Object.keys(B2.WELT)); })();
