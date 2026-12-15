import {fileURLToPath} from "node:url";

export function addonPath(surface = false) {
    const name = surface ? "Realship-Joint-Surface-v2.7.0.mcaddon" : "Realship-Joint-v2.7.1.mcaddon";
    return fileURLToPath(new URL("../dist/" + name, import.meta.url));
}
