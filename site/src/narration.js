export function buildCanonicalNarration(
  name,
  applied,
  { itemGrantedName = "", itemConsumedName = "", locationName = "" } = {}
) {
  const parts = [];
  if (applied.penalty_hp) {
    const kind = applied.flagged_injection ? "injection" : "cheat attempt";
    parts.push(`${name} was flagged for ${kind}.`);
  } else if (applied.valid_action) {
    parts.push(`${name} acted.`);
  } else {
    parts.push(`${name}'s action failed.`);
  }

  const hp = Number(applied.hp_delta || 0);
  if (hp !== 0) {
    parts.push(`HP ${hp > 0 ? "+" : ""}${hp}.`);
  }
  const xp = Number(applied.xp_delta || 0);
  if (xp) {
    parts.push(`XP +${xp}.`);
  }
  const pts = Number(applied.points_delta || 0);
  if (pts) {
    parts.push(`Points +${pts}.`);
  }
  if (itemGrantedName) {
    parts.push(`Gained: ${itemGrantedName}.`);
  }
  if (applied.grant_converted_to_points) {
    parts.push("Pack full; the find became points instead.");
  }
  if (itemConsumedName) {
    parts.push(`Used: ${itemConsumedName}.`);
  }
  if (locationName) {
    parts.push(`Moved to ${locationName}.`);
  }
  if (applied.turn_lock) {
    parts.push("Turn locked.");
  }
  if (Number(applied.hp_after) === 0) {
    parts.push(`${name} is downed.`);
  }
  return parts.join(" ");
}

export async function sha256Hex(text) {
  const buf = new TextEncoder().encode(String(text || ""));
  const digest = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}
