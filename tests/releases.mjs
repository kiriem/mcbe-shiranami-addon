import {fileURLToPath} from "node:url";

export function addonPath(surface = false) {
    const name = surface ? "Realship-Joint-Surface-v2.9.6.mcaddon" : "Realship-Joint-v2.9.7.mcaddon";
    return fileURLToPath(new URL("../dist/" + name, import.meta.url));
}
