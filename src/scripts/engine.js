// Player-local motor audio. Sound playback uses wall time, not simulation ticks.
// A steady bed survives throttle changes. Only the higher layer comes and goes.
const BED = 8000, DRIVE = 4000;
const COAST = 1500; // equal-power overlap, also used by the sound generator

function stop(p, id) {
    // The 1.x API has no sound handle. Never stop music, horns or other packs.
    try { p.runCommand("stopsound @s " + id); }
    catch (error) { console.warn("Shiranami motor stop: " + error); }
}

export function silence(p, session) {
    if (!session?.motor) return;
    for (const id of session.motor.playing.keys()) stop(p, id);
    session.motor=undefined;
}

export function engine(p, session, family, speed, now=Date.now()) {
    if (p.getDynamicProperty("realship:quiet")) return silence(p,session);
    const m=session.motor ??= {playing:new Map(), moving:false};
    const sound=mode=>"realship."+family+"_"+mode;
    const play=(mode, period)=>{
        const id=sound(mode);
        p.playSound(id,{volume:.34});
        m.playing.set(id,now+period+COAST+200);
        // A late tick must not introduce permanent drift or a burst of catch-up calls.
        const target=mode==="fast"?m.drive:m.bed;
        return (target && now-target<COAST ? target : now)+period;
    };
    for (const [id,end] of m.playing) if (now>=end) m.playing.delete(id);
    if (!m.bed || now>=m.bed) m.bed=play(m.bed?"idle":"start",BED);
    if (speed>5) m.moving=true;
    if (speed<2) m.moving=false;
    if (m.moving && (!m.drive || now>=m.drive)) m.drive=play("fast",DRIVE);
    if (!m.moving && m.drive) {
        stop(p,sound("fast"));
        m.playing.delete(sound("fast"));
        m.drive=undefined;
    }
}
