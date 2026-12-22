import fs from "node:fs";
import path from "node:path";
import { EpisodeSchema } from "../schemas/episode";

function validateEpisodeFile(epPath: string, claimsPath?: string) {
  const raw = JSON.parse(fs.readFileSync(epPath, "utf-8"));
  const ep = EpisodeSchema.parse(raw);

  // Check unique IDs
  const entityIds = new Set(ep.entities.map((e) => e.id));
  if (entityIds.size !== ep.entities.length) throw new Error("Duplicate entity IDs");

  const regionIds = new Set(ep.regions.map((r) => r.id));
  if (regionIds.size !== ep.regions.length) throw new Error("Duplicate region IDs");

  const overlayIds = new Set(ep.overlays.map((o) => o.id));
  if (overlayIds.size !== ep.overlays.length) throw new Error("Duplicate overlay IDs");

  // Reject fixture dataset in production episodes
  if (!ep.isDemo) {
    for (const mg of ep.mapGroups) {
      if (mg.regionDatasetId.includes("fixture")) {
        throw new Error(`Production episode ${ep.episodeId} cannot use fixture dataset ${mg.regionDatasetId}`);
      }
    }
    if (claimsPath && fs.existsSync(claimsPath)) {
      const claimsData = JSON.parse(fs.readFileSync(claimsPath, "utf-8"));
      const validClaims = new Set((claimsData.claims ?? []).map((c: { id: string }) => c.id));
      for (const b of ep.beats) {
        for (const cid of b.claimIds) {
          if (!validClaims.has(cid)) {
            throw new Error(`Unresolved claimId "${cid}" in beat ${b.id}`);
          }
        }
      }
    }
  }

  // Check timeline bounds
  for (const b of ep.beats) {
    if (b.startFrame >= b.endFrame || b.endFrame > ep.durationFrames) {
      throw new Error(`Invalid beat bounds in ${b.id}`);
    }
    for (const ev of b.events) {
      if (ev.at < 0 || ev.at >= ep.durationFrames) {
        throw new Error(`Event out of range at frame ${ev.at} in beat ${b.id}`);
      }
    }
  }

  console.log(`PASS: ${ep.episodeId} (${ep.durationFrames}f @ ${ep.fps}fps, isDemo=${ep.isDemo})`);
}

const root = process.cwd();
validateEpisodeFile(path.join(root, "episodes/showcase-12s/episode.json"));
validateEpisodeFile(
  path.join(root, "episodes/ep-001/episode.json"),
  path.join(root, "episodes/ep-001/claims.json")
);
