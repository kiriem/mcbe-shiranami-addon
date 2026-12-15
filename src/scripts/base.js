// Build in air, offset to the east. Check the full envelope before placing a block.
import { ActionFormData } from "@minecraft/server-ui";
import { tell, dist } from "./dock.js";

export function blueprint(air) {
    const cells=new Map(),w=air?33:25,len=air?53:27;
    const put=(x,y,z,t)=>cells.set(x+","+y+","+z,{x,y,z,t:"minecraft:"+t});
    const fill=(x0,x1,y0,y1,z0,z1,t)=>{
        for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) put(x,y,z,t);
    };
    const wall="light_gray_concrete",light="sea_lantern",dark="gray_concrete";
    fill(0,w-1,0,0,0,len-1,dark);
    if (air) {
        fill(0,12,0,0,0,52,"black_concrete");
        for (let z=0;z<len;z++) {
            for (const x of [0,12]) put(x,0,z,z%4===0?light:"white_concrete");
            if (z%6<3) put(6,0,z,"white_concrete");
            if (z>1&&z<6 || z>46&&z<51) for(const x of [2,4,8,10]) put(x,0,z,"white_concrete");
        }
        fill(13,25,0,0,29,29,"yellow_concrete");
    }
    const x=w-10,z=len-11;
    for (let i=-8;i<=8;i++) for (let j=-8;j<=8;j++) {
        if(Math.abs(Math.hypot(i,j)-7)<.49) put(x+i,0,z+j,"yellow_concrete");
        if ((Math.abs(i)===2 && Math.abs(j)<=3) || (j===0 && Math.abs(i)<2)) put(x+i,0,z+j,"white_concrete");
        if (Math.abs(i)===7&&Math.abs(j)===7) put(x+i,0,z+j,light);
    }
    const left=air?14:1, right=w-2,back=air?20:7;
    for (const side of [left,right]) fill(side,side,1,5,1,back,wall);
    fill(left,right,1,5,1,1,wall);
    fill(left,right,6,6,1,back+1,"blue_concrete");
    for (let i=left+1;i<right;i+=3) {
        put(i,5,back,light);
        fill(i,i,1,2,1,1,"blue_stained_glass");
        fill(i,i,6,6,3,back-1,light);
    }
    if(air) {
        fill(25,29,7,10,4,8,wall);
        fill(24,30,11,11,3,9,dark);
        fill(24,30,12,13,3,9,"cyan_stained_glass");
        fill(25,29,12,13,4,8,light);
        fill(24,30,14,14,3,9,wall);
        fill(27,27,15,17,6,6,"iron_bars");
        put(27,18,6,light);
    }
    return {cells:[...cells.values()],w,len,height:air?19:7};
}
export function build(dim,origin,plan) {
    const {x,y,z}=origin;
    for(let dx=0;dx<plan.w;dx++) for(let dz=0;dz<plan.len;dz++) {
        for(let dy=0;dy<plan.height;dy++) {
            const block=dim.getBlock({x:x+dx,y:y+dy,z:z+dz});
            if (!block?.isAir) return false;
        }
    }
    const done=[];
    try {
        for(const c of plan.cells) {
            const b=dim.getBlock({x:x+c.x,y:y+c.y,z:z+c.z});
            if (!b?.isAir) throw Error("occupied");
            b.setType(c.t);done.push([b,c.t]);
        }
        return true;
    } catch (e) {
        for (const [b,t] of done.reverse()) if (b.typeId===t) b.setType("minecraft:air");
        throw e;
    }
}
export async function base(p) {
    if (String(p.getGameMode()).toLowerCase()!=="creative") return tell(p,"設営はクリエイティブ専用です");
    const sel=await new ActionFormData().title("基地設営").body("東側の空中に床を敷きます。平地の中央付近で使ってください。")
        .button("飛行場  /  滑走路・格納庫・管制塔").button("沿岸基地  /  車庫・ヘリポート").show(p);
    if(sel.canceled)return;
    const plan=blueprint(sel.selection===0),d=p.dimension,pos=p.location;
    const x=Math.floor(pos.x)+4,y=Math.floor(pos.y),z=Math.floor(pos.z)-Math.floor(plan.len/2);
    const ok=await new ActionFormData().title("設営範囲の確認").body("北西端  "+[x,y,z].join(", ")+"\n南東上端  "+[x+plan.w-1,y+plan.height-1,z+plan.len-1].join(", ")+"\n"+plan.cells.length+" ブロックを設置します。空気以外があれば中止します。自動取り消しはありません。")
        .button("戻る").button("この範囲に設営").show(p);
    if(ok.canceled || ok.selection!==1 || p.dimension.id!==d.id || dist(p.location,pos)>3 ||
       String(p.getGameMode()).toLowerCase()!=="creative") return;
    try {
        if (d.getEntities({location:{x,y,z},volume:{x:plan.w,y:plan.height,z:plan.len}}).length)
            return tell(p,"範囲内にエンティティがいます");
        tell(p,build(d,{x,y,z},plan)?"設営完了  東側を確認してください":"空き地が足りません。少し高い位置でお試しください");
    } catch {tell(p,"設営を中止しました。高さと読み込み範囲を確認してください");}
}
