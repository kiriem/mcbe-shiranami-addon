// Purely visual deck displays. Each trail runs on the client and expires there.
import { ItemStack, MolangVariableMap, system, world } from "@minecraft/server";
import { frame } from "./deck.js";

const displays = [
    {key:"flare", delay:22},
    {key:"pulse", delay:20},
    {key:"comet", delay:36}
];
// Decorative origins on the three game models, in blocks from their pivots.
const decks = new Map([
    // X, Y, Z of the forward light and the vertical column on the deck.
    ["realship:shiranami", [[0,4.2,-12], [0,2.68,-7.1]]],
    ["realship:asahi", [[3.45,5.34,-21], [3.45,4.49,-21]]],
    ["realship:hayate", [[0,3.0,-6], [0,1.74,-6]]]
]);
const active = new Set();

function canDisplay(player, ship) {
    if (!ship || !decks.has(ship.typeId)) return false;
    const ride = ship.getComponent("minecraft:rideable");
    return ride.getRiders()[ride.controllingSeat]?.id === player.id;
}

// Allocate each color independently so a full inventory can be retried later.
export function issueLights(player,ship) {
    if (!canDisplay(player,ship)) return "";
    const bag = player.getComponent("minecraft:inventory")?.container;
    if (!bag) return "";
    const present = new Set(), free = [];
    for (let slot=0;slot<bag.size;slot++) {
        const stack=bag.getItem(slot);
        if (stack) present.add(stack.typeId);
        else free.push(slot);
    }
    let added=0;
    for (const {key} of displays) {
        const id="realship:"+key, flag=id+"_issued";
        if (present.has(id) || player.getDynamicProperty(flag)) continue;
        if (!free.length) return "光の演出は空き枠を作って再乗艦";
        bag.setItem(free.shift(),new ItemStack(id,1));
        player.setDynamicProperty(flag,true);
        added++;
    }
    return added ? "光の演出を追加  持ち物から選択" : "";
}

function draw(ship,key,index) {
    const f=frame(ship),vertical=key==="comet";
    const p=f.world(...decks.get(ship.typeId)[vertical?1:0]);
    const vars=new MolangVariableMap();
    vars.setFloat("variable.rs_x",vertical?0:-f.s);
    vars.setFloat("variable.rs_z",vertical?0:f.c);
    vars.setFloat("variable.rs_step",index%3);
    try {
        ship.dimension.spawnParticle("realship:"+key+"_star",p,vars);
        ship.dimension.spawnParticle("realship:"+key+"_trail",p,vars);
    } catch (error) {
        // An unloaded chunk can reject a particle. Never retry beyond the display.
        if (index===0) console.warn("Realship lights: "+error);
    }
}

function play(player,display) {
    if (player.typeId!=="minecraft:player") return;
    const ship=player.getComponent("minecraft:riding")?.entityRidingOn;
    if (!canDisplay(player,ship)) {
        player.onScreenDisplay.setActionBar("§eあたご・いずも・わかさの操縦席で使えます");
        return;
    }
    const {key,delay}=display;
    const token=ship.id+"/"+key;
    if (active.has(token)) return;
    active.add(token);
    system.runTimeout(()=>active.delete(token),delay);
    draw(ship,key,0);
    if (key==="pulse") {
        for (let i=1;i<6;i++) system.runTimeout(()=>{
            if (!active.has(token) || !player.isValid() || !ship.isValid()) return;
            const current=player.getComponent("minecraft:riding")?.entityRidingOn;
            if (current?.id===ship.id && canDisplay(player,current)) draw(current,key,i);
        },i*2);
    }
    player.startItemCooldown("realship_"+key,delay);
}

world.beforeEvents.worldInitialize.subscribe(({itemComponentRegistry})=>{
    for (const display of displays) {
        const use=({source})=>play(source,display);
        itemComponentRegistry.registerCustomComponent("realship:show_"+display.key,{onUse:use,onUseOn:use});
    }
});
