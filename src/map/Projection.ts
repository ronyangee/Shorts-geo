import { geoMercator, geoPath, GeoPermissibleObjects } from "d3-geo";
import { LAYOUT } from "../theme/tokens";

export type LonLat = [number, number];
export type WorldPoint = [number, number];

export interface MapProjectionContext {
  project: (coords: LonLat) => WorldPoint;
  pathGenerator: ReturnType<typeof geoPath>;
  projectRasterBounds: (bounds: [number, number, number, number]) => {
    x: number;
    y: number;
    width: number;
    height: number;
  };
}

export function createMapProjection(options: {
  fitObject?: GeoPermissibleObjects;
  fitBounds?: [LonLat, LonLat];
  rotateLon?: number;
}): MapProjectionContext {
  const projection = geoMercator();
  if (options.rotateLon !== undefined) {
    projection.rotate([options.rotateLon, 0]);
  }
  const { xMin, xMax, yMin, yMax } = LAYOUT.mapWindow;

  if (options.fitObject) {
    projection.fitExtent(
      [
        [xMin + 24, yMin + 24],
        [xMax - 24, yMax - 24],
      ],
      options.fitObject
    );
  } else if (options.fitBounds) {
    const [[w, s], [e, n]] = options.fitBounds;
    const fc: GeoPermissibleObjects = {
      type: "FeatureCollection",
      features: [
        {
          type: "Feature",
          properties: {},
          geometry: {
            type: "Polygon",
            coordinates: [
              [
                [w, s],
                [w, n],
                [e, n],
                [e, s],
                [w, s],
              ],
            ],
          },
        },
      ],
    };
    projection.fitExtent(
      [
        [xMin + 24, yMin + 24],
        [xMax - 24, yMax - 24],
      ],
      fc
    );
  } else {
    projection.translate([LAYOUT.mapWindow.centerX, LAYOUT.mapWindow.centerY]).scale(150);
  }

  const project = (coords: LonLat): WorldPoint => {
    const p = projection(coords);
    if (!p) {
      throw new Error(`Invalid geographic anchor: [${coords[0]}, ${coords[1]}]`);
    }
    return [p[0], p[1]];
  };

  const pathGenerator = geoPath(projection);

  const projectRasterBounds = (bounds: [number, number, number, number]) => {
    const [west, south, east, north] = bounds;
    const nw = project([west, north]);
    const se = project([east, south]);
    return {
      x: nw[0],
      y: nw[1],
      width: se[0] - nw[0],
      height: se[1] - nw[1],
    };
  };

  return { project, pathGenerator, projectRasterBounds };
}
