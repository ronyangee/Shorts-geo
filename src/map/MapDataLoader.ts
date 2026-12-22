import * as topojson from "topojson-client";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import countries50m from "../../public/maps/countries-50m.json";
import countries110m from "../../public/maps/countries-110m.json";
import rasterManifest from "../../public/maps/rasters/manifest.json";

export interface RasterAssetMeta {
  id: string;
  path: string;
  crs: string;
  bounds: [number, number, number, number];
  width: number;
  height: number;
  source: string;
  license: string;
}

export function getRasterAsset(id: string): RasterAssetMeta {
  const found = (rasterManifest.rasters as RasterAssetMeta[]).find((r) => r.id === id);
  if (!found) {
    throw new Error(`Raster asset not found: ${id}`);
  }
  return found;
}

// Synthetic fixture polygons for the 9.2B 12-second validation showcase (non-factual DEMO)
const FIXTURE_ADMIN_V1: FeatureCollection<Geometry> = {
  type: "FeatureCollection",
  features: [
    {
      type: "Feature",
      id: "fixture-north",
      properties: { name: "DEMO North" },
      geometry: {
        type: "Polygon",
        coordinates: [
          [
            [-4.0, 48.0],
            [-4.0, 53.5],
            [6.0, 53.5],
            [6.0, 48.0],
            [-4.0, 48.0],
          ],
        ],
      },
    },
    {
      type: "Feature",
      id: "fixture-south",
      properties: { name: "DEMO South" },
      geometry: {
        type: "Polygon",
        coordinates: [
          [
            [-4.0, 42.5],
            [-4.0, 48.0],
            [6.0, 48.0],
            [6.0, 42.5],
            [-4.0, 42.5],
          ],
        ],
      },
    },
  ],
};

export function loadRegionDataset(datasetId: string): FeatureCollection<Geometry> {
  if (datasetId === "fixture-admin-v1") {
    return FIXTURE_ADMIN_V1;
  }
  if (datasetId === "ne-50m-admin0") {
    const topo = countries50m as unknown as Parameters<typeof topojson.feature>[0];
    const obj = (countries50m as unknown as { objects: { countries: Parameters<typeof topojson.feature>[1] } }).objects.countries;
    const fc = topojson.feature(topo, obj) as unknown as FeatureCollection<Geometry>;
    // Normalize string IDs (ISO numeric like "826" for UK, "250" for France)
    return {
      type: "FeatureCollection",
      features: fc.features.map((f) => ({
        ...f,
        id: String(f.id ?? f.properties?.iso_n3 ?? f.properties?.name ?? ""),
      })),
    };
  }
  if (datasetId === "ne-110m-admin0") {
    const topo = countries110m as unknown as Parameters<typeof topojson.feature>[0];
    const obj = (countries110m as unknown as { objects: { countries: Parameters<typeof topojson.feature>[1] } }).objects.countries;
    const fc = topojson.feature(topo, obj) as unknown as FeatureCollection<Geometry>;
    return {
      type: "FeatureCollection",
      features: fc.features.map((f) => ({
        ...f,
        id: String(f.id ?? f.properties?.iso_n3 ?? f.properties?.name ?? ""),
      })),
    };
  }
  throw new Error(`Unknown regionDatasetId: ${datasetId}`);
}

export function findFeatureById(
  fc: FeatureCollection<Geometry>,
  featureId: string
): Feature<Geometry> | undefined {
  return fc.features.find(
    (f) => String(f.id) === featureId || String(f.properties?.name) === featureId
  );
}
