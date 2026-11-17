const SCENE_PREFIX = "semantic-observatory:scene:v1:";
const LAST_SCENE_KEY = "semantic-observatory:last-scene:v1";

export async function hashSource(source) {
  const bytes = new TextEncoder().encode(source);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
}

export function sceneKey(source) {
  return `${SCENE_PREFIX}${source.contentHash}:${encodeURIComponent(source.displayName)}`;
}

export function parseScene(text) {
  let scene;
  try {
    scene = JSON.parse(text);
  } catch {
    throw new Error("The scene file is not valid JSON.");
  }
  if (
    scene?.type !== "semantic_observatory_scene" ||
    scene.version !== 1 ||
    !/^[a-f0-9]{64}$/.test(scene.source?.contentHash || "") ||
    typeof scene.source?.displayName !== "string" ||
    !Array.isArray(scene.ui?.semanticCards) ||
    typeof scene.ui?.filterOptions !== "object" ||
    !scene.ui?.filterOptions ||
    !Object.values(scene.ui.filterOptions).every((values) => Array.isArray(values) && values.every((value) => typeof value === "string")) ||
    typeof scene.ui?.stats?.cards !== "number" ||
    typeof scene.edits !== "object" ||
    !scene.edits ||
    !scene.ui.semanticCards.every((card) =>
      typeof card?.id === "string" &&
      typeof card.title === "string" &&
      typeof card.kind === "string" &&
      typeof card.role === "string" &&
      card.source && typeof card.source === "object" &&
      (!card.relations || (Array.isArray(card.relations) && card.relations.every((relation) => typeof relation.target === "string"))) &&
      (!card.dfg || (Array.isArray(card.dfg.nodes) && Array.isArray(card.dfg.edges)))
    ) ||
    !Object.values(scene.edits).every((edit) => typeof edit?.role === "string" && typeof edit.description === "string")
  ) {
    throw new Error("The file is not a supported Semantic Observatory scene.");
  }
  return scene;
}

export function loadScene(key, storage) {
  try {
    const text = (storage ?? localStorage).getItem(key);
    return text ? parseScene(text) : null;
  } catch {
    return null;
  }
}

export function loadLastScene(storage) {
  try {
    const target = storage ?? localStorage;
    return loadScene(target.getItem(LAST_SCENE_KEY), target);
  } catch {
    return null;
  }
}

export function saveScene(scene, storage) {
  const target = storage ?? localStorage;
  const key = sceneKey(scene.source);
  const text = JSON.stringify(scene);
  parseScene(text);
  target.setItem(key, text);
  target.setItem(LAST_SCENE_KEY, key);
  return key;
}

export function listScenes(storage) {
  try {
    const target = storage ?? localStorage;
    const scenes = [];
    for (let index = 0; index < target.length; index += 1) {
      const key = target.key(index);
      if (!key?.startsWith(SCENE_PREFIX)) continue;
      const scene = loadScene(key, target);
      if (scene) scenes.push({ key, name: scene.source.displayName, hash: scene.source.contentHash, savedAt: scene.savedAt });
    }
    return scenes.sort((left, right) => (right.savedAt || "").localeCompare(left.savedAt || ""));
  } catch {
    return [];
  }
}
