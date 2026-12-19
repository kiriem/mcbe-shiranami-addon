import { engine, silence } from "./engine.js";
import { ItemStack, system, world } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { frame, visit, currentDeck, berthView, returnToBridge } from "./deck.js";
import { board, deploy, elevator, yard, nearby, speed, tell, dist, kind, riding, riders, isBay, hasCargo, busy, deckUnder, rotors, attach, launch, helipad } from "./dock.js";
import { tenderMenu } from "./tender.js";
import { base } from "./base.js";

const dives=__DIVE__;
const boats={tender:[0,.72,-2.1,1.76],asazuki:[0,2.15,-9,27],asahi:[3.45,4.8,-21,40],shiranami:[0,2.71,-9,28],hayate:[0,1.45,-5,16],kuroshio:[0,1,-6,10],
    osumi:[0,3.96,-10,31],mogami:[0,2.55,-6,20],shirase:[0,3.49,-6,23],lcac:[0,3.46,-4,5]};
const air={mh225:[1.02,6.14],f35b:[3,6.8],f15j:[3.91,8.5],f22:[3.53,7.95],blue:[2.72,6.06],v22:[4.93,7.57],
    c2:[10.38,16.3],ch47:[1.1,6.41],p1:[10.97,20.03],sh60k:[1.2,6]};
const ground=new Set(["hmv","tanker","tug","amphib","medic","truck"]);
const jets=["f22","f35b","f15j","blue"];
const playerUnsafe=p=>p.getComponent("minecraft:health")?.currentValue<=0 || p.isFlying || p.isGliding;
const sessions=new Map(),open=new Set(),views=new Map();
function recognized(e) {
    const k=kind(e);
    return e?.typeId.startsWith("realship:") && (boats[k]||air[k]||ground.has(k));
}
function clearView(p) {
    if (views.delete(p.id)) p.camera.clear();
}
function setView(p,e,mode) {
    if (riding(p)?.id!==e.id || playerUnsafe(p)) return;
    clearView(p);
    if (mode) views.set(p.id,{id:e.id,mode});
}
// Share the rounding rule between the guide and the initial heading lock,
// including exactly diagonal approaches and the wrap at north.
const axes=[
    {direction:"北",yaw:-180,x:0,z:-1}, {direction:"東",yaw:-90,x:1,z:0},
    {direction:"南",yaw:0,x:0,z:1}, {direction:"西",yaw:90,x:-1,z:0}
];
function nearestAxis(ship) {
    const heading=(ship.getRotation().y+540)%360;
    const quarter=Math.round(heading/90);
    return {axis:axes[quarter%4],delta:quarter*90-heading};
}
function atHelm(p,ship) {
    const ride=ship.getComponent("minecraft:rideable");
    return ride.getRiders()[ride.controllingSeat]?.id===p.id;
}
function holdBow(p,ship,axis) {
    // Steering can copy the rider's yaw back to the hull after the form closes.
    // Correct only drift, preserving both pitches. North can be +180 or -180.
    for (const entity of [p,ship]) {
        const {x,y}=entity.getRotation();
        if ((y-axis.yaw)%360!==0) entity.setRotation({x,y:axis.yaw});
    }
}
function setBowLock(p,ship,view,enabled) {
    if (views.get(p.id)!==view || view.mode!=="top" || riding(p)?.id!==ship.id ||
        playerUnsafe(p) || !atHelm(p,ship)) return;
    if (!enabled) {
        delete view.axis;
        tell(p,"船首の固定を解除しました");
        return;
    }
    const {axis}=nearestAxis(ship);
    const v=ship.getVelocity();
    holdBow(p,ship,axis);
    view.axis=axis;
    // Redirect existing momentum once. Holding the heading adds no thrust.
    const along=Math.sign(v.x*axis.x+v.z*axis.z)*Math.hypot(v.x,v.z);
    if (v.x || v.z) ship.applyImpulse({x:axis.x*along-v.x,y:0,z:axis.z*along-v.z});
    tell(p,"船首を"+axis.direction+"に固定しました");
}
export function berthAxis(p,ship) {
    const view=views.get(p.id);
    return view?.id===ship.id ? view.axis : undefined;
}
export function berthGuide(p,ship) {
    const view=views.get(p.id);
    if (view?.mode!=="top" || view.id!==ship.id) return "";
    const {axis:{direction},delta}=nearestAxis(ship);
    const angle=Math.abs(delta).toFixed(1);
    const alignment=angle==="0.0" ? "§a"+direction+"向き  0.0°" :
        "§f"+direction+"まで"+(delta>0?"右":"左")+" "+angle+"°";
    return "§b北↑  "+alignment+(view.axis?"  §e固定中":"")+(view.depth===undefined?"":"  §f深度 "+view.depth+" b");
}
function bridge(p,e) {
    const here=riding(p);
    if (here?.id===e.id) {
        clearView(p);
        p.setRotation({x:0,y:e.getRotation().y});
    } else if (here || (!currentDeck(p) && !closeToHull(p,e)) || !returnToBridge(p,e)) {
        tell(p,"停船中の甲板で、操舵席が空いているときに使えます");
    }
}
function closeToHull(p,e) {
    const f=frame(e),{x,z}=f.local(p.location),[cx,w,front,back]=boats[kind(e)];
    return Math.abs(x-cx)<w+1.4 && z>front-7 && z<back+2.5 && Math.abs(p.location.y-e.location.y)<41;
}
function find(p) {
    const aboard=riding(p);
    if (aboard) return recognized(aboard)?aboard:undefined;
    const deck=currentDeck(p);
    if (deck) return deck;
    const near=["realship_ground","realship_aircraft","realship"].flatMap(f=>nearby(p,f,f==="realship"?69:16));
    return near.filter(e=>recognized(e) && (dist(e.location,p.location)<14 || boats[kind(e)] && closeToHull(p,e)))
        .sort((a,b)=>dist(a.location,p.location)-dist(b.location,p.location))[0];
}
function toggle(e,key) {
    const prop="realship:"+key;
    e.setProperty(prop,!e.getProperty(prop));
}
async function panel(p) {
    const e=find(p),k=kind(e);
    const form=new ActionFormData().title("しらなみ   /   運用端末");
    const actions=[];
    function button(label,fn) {form.button(label);actions.push(fn);}
    if (recognized(e)) {
        const here=riding(p),pilot=here?.id===e.id;
        const view=views.get(p.id),mode=view?.id===e.id?view.mode:undefined;
        if (boats[k] && pilot) {
            if (mode==="top" && atHelm(p,e)) {
                const lock=!view.axis;
                button(lock?"船首のずれを0°にする":"船首の固定を解除",()=>setBowLock(p,e,view,lock));
            }
            button(mode==="top"?"視点切替  /  通常視点に戻す":"視点切替  /  上から見る",()=>
                setView(p,e,mode==="top"?undefined:"top"));
            if (k!=="tender") button("艦橋に戻る",()=>bridge(p,e));
        }
        tenderMenu(p,e,button);
        if (boats[k]&&k!=="tender"&&!here&&!p.isFlying) {
            button("艦橋に戻る",()=>bridge(p,e));
            button("甲板へ",()=>visit(p,e)||tell(p,"停船中のみ利用できます"));
            if (k==="asazuki" && !hasCargo(e)) button("後部甲板に MH225 を配置",()=>deploy(p,e));
            if (helipad(e) && hasCargo(e)) button("後部甲板のヘリに搭乗",()=>board(p,e));
            if (k==="shiranami") button("艦内見学  /  CIC",()=>{
                if (!visit(p,e,"cic")) tell(p,"停船して甲板から入ってください");
            });
            if (k==="asahi") {
                button("艦橋の見張り台へ",()=>visit(p,e,"bridge"));
                button("格納庫へ",()=>visit(p,e,"hangar"));
                button(e.getProperty("realship:lowered")?"リフトを上げる":"リフトを下げる",()=>elevator(p,e));
                if (!hasCargo(e)) {
                    button("F-35B をリフトに配置",()=>deploy(p,e));
                    button("甲板の F-35B をリフトへ",()=>yard(p,e));
                } else button("甲板の F-35B に搭乗",()=>board(p,e));
            }
            if(k==="kuroshio"||k==="asahi") button(k==="kuroshio"?"艦内見学  /  操縦室":"艦内見学  /  管制室",()=>{
                if(!visit(p,e,"office"))tell(p,"停船・浮上させてください");
            });
        }
        if(k==="kuroshio" && pilot && dives)
            button(mode==="scope"?"潜望鏡を収納":"潜望鏡  /  海面を見る",()=>setView(p,e,mode==="scope"?undefined:"scope"));
        if(["c2","v22","ch47","lcac","osumi"].includes(k))
            button(e.getProperty("realship:open")?"後部ドアを閉じる":"後部ドアを開く",()=>{
                if (speed(e)>.95 || Math.abs(e.getVelocity().y)>.14) return tell(p,"停止時に操作してください");
                toggle(e,"open");
            });
        if (isBay(e) && k!=="asahi" && !helipad(e)) button(k==="tug"?(hasCargo(e)?"牽引を解除":"近くの航空機を牽引"):
            hasCargo(e)?"車両を降ろす":"近くの車両を積む",()=>yard(p,e));
        if (k==="f35b" && pilot) button(e.getDynamicProperty("realship:vertical")?"通常飛行へ":"垂直着陸モード",()=>{
            e.setDynamicProperty("realship:vertical",!e.getDynamicProperty("realship:vertical"));
        });
        if (k==="blue") {
            button(e.getProperty("realship:formation")?"単機飛行へ":"3機編隊に切替",()=>toggle(e,"formation"));
            for (const [color,name] of [["tricolor","赤・白・青"],["white","白"],["crimson","赤"],["azure","青"],["off","停止"]])
                button("スモーク  /  "+name,()=>e.setDynamicProperty("realship:smoke",color));
        }
        if (k==="tanker") button("近くの航空機に給油",()=>{
            const target=nearby(e,"realship_aircraft",14).find(t=>speed(t)<.8);
            if (!target || speed(e)>.8) return tell(p,"航空機の近くに停車してください");
            target.setDynamicProperty("realship:fuel",6000);
            tell(p,"給油完了  飛行中は残量を表示");
        });
        if (k==="medic") button("応急手当",()=>p.addEffect("regeneration",140,{amplifier:1,showParticles:false}));
    }
    button(p.getDynamicProperty("realship:quiet")?"エンジン音をオン":"エンジン音をオフ",()=>p.setDynamicProperty("realship:quiet",!p.getDynamicProperty("realship:quiet")));
    button(p.getDynamicProperty("realship:low")?"通常エフェクトに戻す":"軽量表示に切替",()=>p.setDynamicProperty("realship:low",!p.getDynamicProperty("realship:low")));
    const axis=boats[k] && berthAxis(p,e);
    const hint=axis?"船首を"+axis.direction+"に固定中。旋回するときは固定を解除してください。":
        boats[k]&&riding(p)?"上空視点は北が上です。0°に揃えると船首の向きを固定します。":"停船中の甲板では、しゃがみを1秒続けると操縦席へ。";
    form.body((e?e.typeId+"   /   "+Math.round(speed(e))+" b/s":"乗り物に近づくか搭乗してください")+"\n"+(k==="tender"?"母艦中央の舷側で停止すると回収できます。":boats[k]&&p.isFlying?"飛行を解除してから甲板メニューを開いてください。":hint));
    const result=await form.show(p);
    if (result.canceled) return;
    if (e && (!e.isValid() || p.dimension.id!==e.dimension.id || dist(p.location,e.location)>(boats[k]?69:46) || (riding(p)&&riding(p).id!==e.id))) return;
    actions[result.selection]?.();
}
world.beforeEvents.worldInitialize.subscribe(({itemComponentRegistry:registry})=>{
    for (const [key,action] of [["terminal",panel],["airport",base]]) {
        const use=({source:p})=>{
            if(p.typeId!=="minecraft:player" || open.has(p.id)) return;
            open.add(p.id);
            system.run(()=>action(p).catch(error=>console.warn("Joint menu "+error)).finally(()=>open.delete(p.id)));
        };
        registry.registerCustomComponent("realship:"+key,{onUse:use,onUseOn:use});
    }
});
function issue(p) {
    if(p.getDynamicProperty("realship:terminalIssued")) return;
    const bag=p.getComponent("minecraft:inventory")?.container;
    if (!bag) return;
    for(let i=0;i<bag.size;i++) if (bag.getItem(i)?.typeId==="realship:terminal") {
        p.setDynamicProperty("realship:terminalIssued",true);return;
    }
    if(!bag.addItem(new ItemStack("realship:terminal",1))) {
        p.setDynamicProperty("realship:terminalIssued",true);
        tell(p,"持ち物に運用端末を追加しました");
    }
}
function depth(p,e,age,view) {
    const scope=view?.mode==="scope";
    const a=e.location;let y=Math.floor(a.y);
    for (;y<Math.min(e.dimension.heightRange.max-1,a.y+96);y++) if (!e.dimension.getBlock({x:a.x,y,z:a.z})?.isLiquid) break;
    if (scope) p.camera.setCamera("minecraft:free",{location:{x:a.x,y:y+1.39,z:a.z},rotation:{x:0,y:p.getRotation().y}});
    const value=Math.max(0,y-a.y).toFixed(1);
    if (view?.mode==="top") view.depth=value;
    else if (age%10===4) tell(p,"深度 "+value+" b   "+Math.round(speed(e))+" b/s"+(scope?"   潜望鏡":""));
}
function runway(e) {
    const f=frame(e);
    for(const x of [-1.52,8.42]) for(let z=-19;z<=38;z+=5) {
        try {e.dimension.spawnParticle("realship:lamp",f.world(x,4.572,z));} catch { /* distant chunk */ }
    }
}
// Slow final approach only. Upward input always wins, and only a dismounted
// aircraft is locked to the ship. Keep horizontal correction below 2 b/s.
function approach(p,e,d) {
    const v=e.getVelocity(),slow=speed(e)<=5;
    const ready=slow && d.gap<=.35 && v.y<=.04;
    if (slow && d.gap<1.3 && v.y<=0) {
        const align=delta=>Math.max(-.09,Math.min(.09,delta*.14));
        const sink=Math.max(-.16,Math.min(.25,-d.gap));
        e.applyImpulse({x:align(d.target.x-e.location.x)-v.x,
            y:Math.max(v.y,sink)-v.y,z:align(d.target.z-e.location.z)-v.z});
    }
    const label=ready?"§a着艦  降りると固定":slow?"甲板まで "+d.gap.toFixed(1)+" b":"§e5 b/s 以下に減速";
    tell(p,d.pad.label+"   "+Math.round(speed(e))+" b/s   "+label);
    return ready;
}
function effects(p,e,s,t) {
    const k=kind(e),v=speed(e),f=frame(e),a=air[k],b=boats[k],low=p.getDynamicProperty("realship:low");
    const fx=(key,x,y,z)=>{
        try {e.dimension.spawnParticle("realship:"+key,f.world(x,y,z));} catch { /* remote end not loaded */ }
    };
    const family=b?"marine":a?rotors.includes(k)?"rotor":"air":"road";
    engine(p,s,family,v);
    const view=views.get(p.id);
    if (view?.mode==="top") p.camera.setCamera("minecraft:free",berthView(e));
    if (k==="kuroshio" && dives && (s.age%10===4 || view?.mode==="scope" && t%2===0)) depth(p,e,s.age,view);
    // Ease onto the top of a low ice sheet or beach without breaking terrain.
    if (["shirase","lcac","amphib"].includes(k) && e.isInWater && t%5===0 && p.inputInfo.getMovementVector().y>.25) {
        const pos=f.world(0,.12,-({shirase:2.91,lcac:1.88,amphib:1.33}[k]));
        const edge=e.dimension.getBlock(pos);
        if (edge && !edge.isLiquid && !edge.isAir && (k!=="shirase" || edge.typeId.endsWith("ice")) &&
            e.dimension.getBlock({...pos,y:pos.y+1})?.isAir && e.getVelocity().y<.12)
            e.applyImpulse({x:0,y:.32,z:0});
    }
    const time=world.getTimeOfDay();
    if (a && t%5===0) {
        const fuel=e.getDynamicProperty("realship:fuel");
        if (fuel>0 && v>2) e.setDynamicProperty("realship:fuel",fuel-5);
        if (rotors.includes(k)) tell(p,Math.round(v)+" b/s  Y "+Math.round(f.o.y)+"   "+Math.round(p.getRotation().y+540)%360+"°"+(fuel!==undefined?"  燃料 "+Math.ceil(fuel/60)+"%":""));
    }
    if (low) return;
    if (time>=12500 && time<=23500 && t%5===0) {
        if (a) {fx("port",a[0],1.41,3);fx("starboard",-a[0],1.41,3);fx("lamp",0,.617,-2);}
        if (b) {
            if(k==="tender") {fx("port",.46,1.48,.75);fx("starboard",-.46,1.48,.75);}
            else {fx("port",b[0]+b[1],1.72,0);fx("starboard",b[0]-b[1],1.72,0);}
            if (k==="asahi") runway(e);
        }
        if(ground.has(k))for(const x of [-.68,.68])fx("lamp",x,.91,-1.77);
    }
    if (b && e.isInWater && v>1.4 && t%Math.max(1,5-Math.floor(v/5))===0)
        for(const side of [-1,1]) {
            fx("spray",b[0]+side*(b[1]+Math.random()*.53),.5,b[3]);
            if(v>8)fx("spray",b[0]+side*b[1]*.87,.55,b[2]+Math.random()*1.8);
        }
    if (!a || v<4) return;
    if (k==="blue") {
        const color=e.getDynamicProperty("realship:smoke")??"tricolor";
        if(color!=="off") for(const i of (e.getProperty("realship:formation")?[-1,0,1]:[0])) {
            const tint=color==="tricolor"?["crimson","white","azure"][i+1]:color;
            const z=a[1]+5*Math.abs(i);
            fx(tint,i*7,.933,z);
            if (v>21) fx(tint,i*7,.933,z+v/40);
        }
    } else if(jets.includes(k)) {
        if (v>30 && p.inputInfo.getMovementVector().y>.55) for(const x of k==="f35b"?[0]:[-.45,.45]) fx("exhaust",x,1.098,a[1]+.25);
        if (v>22 && f.o.y>100 && t%2===0) for(const x of [-a[0],a[0]])fx("trail",x,1.15,4.89);
    }
}
system.runInterval(()=>{
    const here=new Set();
    for (const p of world.getAllPlayers()) try {
        here.add(p.id);
        const e=riding(p),t=system.currentTick;
        let s=sessions.get(p.id);
        const view=views.get(p.id);
        if (view && (view.id!==e?.id || !e?.isValid() || e.dimension.id!==p.dimension.id || playerUnsafe(p))) clearView(p);
        else if (view?.axis) {
            // Correct before computing the camera centre from the hull rotation.
            if (atHelm(p,e)) holdBow(p,e,view.axis);
            else delete view.axis;
        }
        if (s && s.id!==e?.id) silence(p,s);
        if (!recognized(e)) {
            if (t%6===0 && !p.getDynamicProperty("realship:low")) {
                const deck=currentDeck(p),time=world.getTimeOfDay();
                if (kind(deck)==="asahi" && time>=12500 && time<=23500) runway(deck);
            }
            sessions.delete(p.id);
            if (s?.deck?.isValid() && !e && p.dimension.id===s.deck.dimension.id &&
                dist(p.location,s.deck.location)<69 && !playerUnsafe(p)) {
                if (s.heli) {
                    if (!s.heli.isValid() || dist(p.location,s.heli.location)>8) continue;
                    const d=deckUnder(s.heli);
                    if (!d?.pad || d.ship.id!==s.deck.id || d.gap>.45 || speed(s.heli)>5 ||
                        s.heli.getVelocity().y>.08 || !attach(s.deck,s.heli)) continue;
                }
                if (visit(p,s.deck) && s.heli) tell(p,"着艦完了  運用端末から再搭乗できます");
            }
            continue;
        }
        if (!s||s.id!==e.id) {
            issue(p);
            s={id:e.id,age:0};sessions.set(p.id,s);
        }
        const k=kind(e);
        effects(p,e,s,t);
        if (rotors.includes(k)||k==="f35b") {
            s.deck=s.heli=undefined;
            if (rotors.includes(k) && !launch(e)) continue;
            const d=deckUnder(e);
            if (d?.pad) {
                if (approach(p,e,d)) {s.deck=d.ship;s.heli=e;}
            } else if (d && d.gap<.64) s.deck=d.ship;
            if (d && !d.pad && rotors.includes(k) && d.gap<.2 && e.getVelocity().y<=0)
                e.applyImpulse({x:0,y:-e.getVelocity().y+Math.min(.35,.15-d.gap),z:0});
        }
        s.age++;
    } catch (e) {
        clearView(p);
        if(system.currentTick%100===0) console.warn("Joint "+e);
    }
    for(const id of sessions.keys()) if(!here.has(id)) sessions.delete(id);
    for(const id of views.keys()) if(!here.has(id)) views.delete(id);
},1);
