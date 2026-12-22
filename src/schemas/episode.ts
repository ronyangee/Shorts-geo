import { z } from "zod";

export const ToneSchema = z.enum([
  "focus",
  "positive",
  "obstacle",
  "route",
  "historical",
  "neutral",
  "warm",
  "cold",
]);

export const LonLatSchema = z.tuple([
  z.number().min(-180).max(180),
  z.number().min(-90).max(90),
]);

export const MapGroupSchema = z.object({
  id: z.string().min(1),
  projection: z.enum(["mercator"]).default("mercator"),
  rasterAssetId: z.string().min(1),
  regionDatasetId: z.string().min(1),
  fitFeatureIds: z.array(z.string()).optional(),
  fitBounds: z.tuple([LonLatSchema, LonLatSchema]).optional(),
  rotateLon: z.number().min(-180).max(180).optional(),
});

export const RegionSchema = z.object({
  id: z.string().min(1),
  featureId: z.string().min(1),
  tone: ToneSchema,
  label: z.string().optional(),
  glow: z.boolean().optional(),
  subduedOpacity: z.number().min(0).max(1).optional(),
});

export const EntitySchema = z.object({
  id: z.string().min(1),
  kind: z.enum(["point", "city", "terminal", "countryAnchor"]),
  coords: LonLatSchema,
  label: z.string(),
  iconId: z.string().optional(),
  tone: ToneSchema.optional(),
  calloutOffset: z.tuple([z.number(), z.number()]).optional(),
});

export const RouteSchema = z.object({
  id: z.string().min(1),
  mode: z.enum(["actual", "schematic", "blocked", "flow"]),
  anchors: z.array(z.string()).min(2),
  coords: z.array(LonLatSchema).optional(),
  style: z.enum(["solid", "dashed", "blocked"]).default("solid"),
  tone: ToneSchema.default("route"),
  label: z.string().optional(),
  arrow: z.boolean().optional(),
});

export const BoundarySchema = z.object({
  id: z.string().min(1),
  coords: z.array(LonLatSchema).min(2),
  tone: ToneSchema.default("warm"),
  style: z.enum(["glow", "dashed"]).default("glow"),
  label: z.string().optional(),
});

export const OverlaySchema = z.discriminatedUnion("kind", [
  z.object({
    id: z.string().min(1),
    kind: z.literal("holoIcon"),
    anchorEntityId: z.string().min(1),
    assetId: z.string().min(1),
    tone: ToneSchema.default("warm"),
    groundRing: z.boolean().default(true),
    offset: z.tuple([z.number(), z.number()]).optional(),
    scale: z.number().optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("flagPole"),
    anchorEntityId: z.string().min(1),
    countryCode: z.enum(["gb", "fr", "es", "eg", "sd", "nl", "be", "mr", "ye", "ve", "tm", "bo", "is", "jo", "il", "us", "cn", "id", "na", "pe", "sn", "br", "et", "tz", "pl", "it", "ro", "fi"]),
    label: z.string().optional(),
    offset: z.tuple([z.number(), z.number()]).optional(),
    scale: z.number().optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("calloutLabel"),
    anchorEntityId: z.string().min(1),
    text: z.string(),
    subText: z.string().optional(),
    offset: z.tuple([z.number(), z.number()]),
    tone: ToneSchema.optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("metricCard"),
    anchorEntityId: z.string().optional(),
    screenPos: z.tuple([z.number(), z.number()]).optional(),
    title: z.string(),
    value: z.string(),
    unit: z.string().optional(),
    subLabel: z.string().optional(),
    tone: ToneSchema.default("focus"),
    claimId: z.string().optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("seoulCompare"),
    screenPos: z.tuple([z.number(), z.number()]).optional(),
    label: z.string().optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("hookShowcase"),
    variant: z.enum(["whittier", "setenil", "guoliang", "ijen", "sandwich", "uros", "retba", "lencois", "dallol", "sailingstones", "natron", "crooked"]),
    screenPos: z.tuple([z.number(), z.number()]).optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("calendarCard"),
    anchorEntityId: z.string().optional(),
    screenPos: z.tuple([z.number(), z.number()]).optional(),
    title: z.string(),
    activeMonths: z.array(z.number().int().min(1).max(12)),
    valueText: z.string(),
    tone: ToneSchema.default("warm"),
    claimId: z.string().optional(),
  }),
  z.object({
    id: z.string().min(1),
    kind: z.literal("climateParticles"),
    regionId: z.string().min(1),
    mode: z.enum(["heat", "snow"]),
    count: z.number().int().min(5).max(55),
    seed: z.string().min(1),
  }),
]);

export const CameraKeyframeSchema = z.object({
  frame: z.number().int().min(0),
  centerEntityId: z.string().optional(),
  centerCoords: LonLatSchema.optional(),
  zoom: z.number().positive(),
});

export const TimelineEventSchema = z.discriminatedUnion("type", [
  z.object({
    at: z.number().int().min(0),
    type: z.literal("region.set"),
    target: z.string(),
    opacity: z.number().min(0).max(1).default(0.68),
    duration: z.number().int().positive().default(12),
    glow: z.boolean().optional(),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("region.clear"),
    target: z.string(),
    duration: z.number().int().positive().default(10),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("boundary.draw"),
    target: z.string(),
    duration: z.number().int().positive().default(36),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("pin.show"),
    target: z.string(),
    duration: z.number().int().positive().default(12),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("pin.hide"),
    target: z.string(),
    duration: z.number().int().positive().default(8),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("route.draw"),
    target: z.string(),
    duration: z.number().int().positive().default(36),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("route.hide"),
    target: z.string(),
    duration: z.number().int().positive().default(8),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("overlay.show"),
    target: z.string(),
    duration: z.number().int().positive().default(12),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("overlay.hide"),
    target: z.string(),
    duration: z.number().int().positive().default(10),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("scene.cut"),
    sceneKind: z.enum(["crossSectionTunnel", "crossSectionShuttle", "crossSectionHeating", "crossSectionCapeHorn", "crossSectionPanamaTerrain", "crossSectionPanamaLocks", "crossSectionDiomedeIslands", "crossSectionDiomedeTime", "crossSectionDiomedeIce", "crossSectionPheasantPhoto", "crossSectionPheasantCalendar", "crossSectionPheasantTreaty", "crossSectionPheasantCloseup", "crossSectionNemoIsland", "crossSectionNemoISS", "crossSectionNemoCemetery", "crossSectionNemoHistory", "crossSectionSvalbardTown", "crossSectionSvalbardPermafrost", "crossSectionSvalbardRules", "crossSectionSvalbardSeedVault", "crossSectionBirTawilSat", "crossSectionBirTawilBorderAnim", "crossSectionBirTawilDualPhoto", "crossSectionBirTawilTugAnim", "crossSectionBirTawilFlagAnim", "crossSectionBaarleDoorPhoto", "crossSectionBaarlePuzzleAnim", "crossSectionBaarleFrontDoorAnim", "crossSectionBaarleCovidPhoto", "crossSectionBaarleTwoNumbers", "crossSectionRichatISS", "crossSectionRichatSeoulCompare", "crossSectionRichatMeteorDebunk", "crossSectionRichatDomeAnim", "crossSectionRichatGround", "crossSectionRichatLandmark", "crossSectionSocotraAlien", "crossSectionSocotraBlood", "crossSectionSocotraDriftAnim", "crossSectionSocotraEndemic", "crossSectionSocotraUnesco", "crossSectionCatatumboStorm", "crossSectionCatatumboThermalAnim", "crossSectionCatatumboSat", "crossSectionCatatumboBeaconAnim", "crossSectionCatatumboVillage", "crossSectionDarvazaAerial", "crossSectionDarvazaCollapseAnim", "crossSectionDarvazaFlames", "crossSectionDarvazaThermalAnim", "crossSectionDarvazaNight", "crossSectionGibraltarRoad", "crossSectionGibraltarBarrierAnim", "crossSectionGibraltarBay", "crossSectionGibraltarTunnelAnim", "crossSectionGibraltarWalk", "crossSectionOrkneyIslander", "crossSectionOrkneyCompareAnim", "crossSectionOrkneyRunway", "crossSectionOrkneyCommuteAnim", "crossSectionOrkneyRecord", "crossSectionUyuniSize", "crossSectionUyuniFormationAnim", "crossSectionUyuniMirror", "crossSectionUyuniDryHex", "crossSectionUyuniLithiumAnim", "crossSectionSilfraPlatesAnim", "crossSectionSilfraDriftAnim", "crossSectionSilfraClearWater", "crossSectionSilfraTempAnim", "crossSectionSilfraLagoon", "crossSectionDeadSeaDepthAnim", "crossSectionDeadSeaSalinityAnim", "crossSectionDeadSeaFloat", "crossSectionDeadSeaSaltPillar", "crossSectionDeadSeaShrinkAnim", "crossSectionWhittierStorm", "crossSectionWhittierTowerAnim", "crossSectionWhittierTunnel", "crossSectionWhittierScheduleAnim", "crossSectionSetenilErosionAnim", "crossSectionSetenilCaveHouseAnim", "crossSectionSetenilCafe", "crossSectionSetenilVillage", "crossSectionGuoliangStairs", "crossSectionGuoliangChiselAnim", "crossSectionGuoliangWindows", "crossSectionGuoliangTourism", "crossSectionIjenCrater", "crossSectionIjenBlueFireAnim", "crossSectionIjenMiner", "crossSectionIjenCarryAnim", "crossSectionNamibBenguelaAnim", "crossSectionNamibTide", "crossSectionNamibFogAnim", "crossSectionUrosReedPhoto", "crossSectionUrosLayerAnim", "crossSectionUrosBoatPhoto",
      "crossSectionRetbaPinkPhoto", "crossSectionRetbaAlgaeAnim", "crossSectionRetbaSaltPhoto", "crossSectionRetbaButterAnim",
      "crossSectionLencoisAerialPhoto", "crossSectionLencoisRockAnim", "crossSectionLencoisLagoonPhoto", "crossSectionLencoisFishAnim",
      "crossSectionDallolPoolPhoto", "crossSectionDallolAcidAnim", "crossSectionDallolSaltPhoto", "crossSectionDallolHeatAnim",
      "crossSectionRacetrackTrailPhoto", "crossSectionRacetrackMysteryAnim", "crossSectionRacetrackClosePhoto", "crossSectionRacetrackIceAnim",
      "crossSectionNatronBloodPhoto", "crossSectionNatronAlkaliAnim", "crossSectionNatronCrustPhoto", "crossSectionNatronCalcifyAnim",
      "crossSectionCrookedRowPhoto", "crossSectionCrookedBendAnim", "crossSectionCrookedTrunkPhoto", "crossSectionCrookedMysteryAnim"
    ]),
    title: z.string().optional(),
    subtitle: z.string().optional(),
    duration: z.number().int().positive(),
  }),
  z.object({
    at: z.number().int().min(0),
    type: z.literal("map.restore"),
    duration: z.number().int().positive().default(8),
  }),
]);

export const HookTitleSchema = z.object({
  from: z.number().int().min(0),
  to: z.number().int().positive(),
  lines: z.array(z.string()).min(1).max(2),
  highlight: z.string().optional(),
  tag: z.string().optional(),
});

export const CaptionSchema = z.object({
  id: z.string().min(1),
  from: z.number().int().min(0),
  to: z.number().int().positive(),
  text: z.string().min(1),
  highlight: z.string().optional(),
});

export const BeatSchema = z.object({
  id: z.string().min(1),
  startFrame: z.number().int().min(0),
  endFrame: z.number().int().positive(),
  mapGroupId: z.string().min(1),
  voiceText: z.string(),
  visualIntent: z.string(),
  claimIds: z.array(z.string()).default([]),
  events: z.array(TimelineEventSchema).default([]),
});

export const EpisodeSchema = z.object({
  schemaVersion: z.literal("2.0"),
  episodeId: z.string().min(1),
  isDemo: z.boolean().default(false),
  themeVersion: z.literal("satellite-atlas-v2"),
  mood: z.enum(["standard", "eerie"]).optional(),
  fps: z.literal(30),
  width: z.literal(1080),
  height: z.literal(1920),
  durationFrames: z.number().int().positive(),
  sourceTag: z.string().optional(),
  mapGroups: z.array(MapGroupSchema).min(1),
  regions: z.array(RegionSchema).default([]),
  entities: z.array(EntitySchema).default([]),
  routes: z.array(RouteSchema).default([]),
  boundaries: z.array(BoundarySchema).default([]),
  overlays: z.array(OverlaySchema).default([]),
  cameraKeyframes: z.array(CameraKeyframeSchema).min(1),
  hookTitles: z.array(HookTitleSchema).default([]),
  beats: z.array(BeatSchema).min(1),
  events: z.array(TimelineEventSchema).default([]),
  captions: z.array(CaptionSchema).default([]),
  hookVisual: z.object({
    fromFrame: z.number().int().min(0).optional(),
    untilFrame: z.number().int().positive(),
    effect: z.enum(["lightning", "lava", "runway", "flight", "mirror", "rift", "saltsea", "none"]),
    photos: z.array(z.object({
      src: z.string(),
      label: z.string(),
    })).min(1).max(2),
  }).optional(),
  audio: z.object({
    voice: z.string().nullable(),
    bgm: z.string().nullable().default(null),
  }),
});

export type EpisodeData = z.infer<typeof EpisodeSchema>;
export type TimelineEvent = z.infer<typeof TimelineEventSchema>;
export type OverlayItem = z.infer<typeof OverlaySchema>;
export type CameraKeyframe = z.infer<typeof CameraKeyframeSchema>;
export type RegionItem = z.infer<typeof RegionSchema>;
export type EntityItem = z.infer<typeof EntitySchema>;
export type RouteItem = z.infer<typeof RouteSchema>;
export type BoundaryItem = z.infer<typeof BoundarySchema>;
